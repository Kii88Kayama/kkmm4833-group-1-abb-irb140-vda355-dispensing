function sysCall_init()
    sim = require('sim')

    -- 1. Retrieve Scene Object Handles & Base Elevation
    robotHandle = sim.getObject('/IRB140')
    baseZ = sim.getObjectPosition(robotHandle, -1)[3]

    local allSceneObjs = sim.getObjectsInTree(sim.handle_scene, sim.handle_all, 0)
    local rawModules = {}
    for i = 1, #allSceneObjs do
        local h = allSceneObjs[i]
        local alias = sim.getObjectAlias(h)
        if alias == 'tip' then
            tipHandle = h
        elseif alias == 'target' then
            targetHandle = h
        elseif alias == 'Station_Sensor' then
            sensorHandle = h
        elseif string.find(string.lower(alias), 'conveyor') and not conveyorHandle then
            conveyorHandle = h
        elseif string.match(alias, '^VDA355_Module_%d+$') then
            pcall(sim.setObjectSpecialProperty, h, sim.objectspecialproperty_detectable)
            local pos = sim.getObjectPosition(h, -1)
            rawModules[#rawModules + 1] = {handle = h, name = alias, initY = pos[2]}
        end
    end

    table.sort(rawModules, function(a, b) return a.initY > b.initY end)
    moduleHandles = {}
    for i = 1, #rawModules do
        moduleHandles[i] = rawModules[i].handle
    end

    -- Switch robot links to static and joints to Kinematic mode
    joints = {}
    local robotTreeObjs = sim.getObjectsInTree(robotHandle, sim.handle_all, 0)
    for i = 1, #robotTreeObjs do
        local h = robotTreeObjs[i]
        pcall(sim.setObjectInt32Param, h, sim.shapeintparam_static, 1)
        pcall(sim.setObjectInt32Param, h, sim.shapeintparam_respondable, 0)
        if pcall(sim.getJointPosition, h) then
            sim.setJointMode(h, sim.jointmode_kinematic, 0)
            joints[#joints + 1] = h
        end
    end

    homePos = sim.getObjectPosition(tipHandle, -1)
    dispenseQuat = sim.getObjectQuaternion(tipHandle, -1)
    sim.setObjectPosition(targetHandle, -1, homePos)
    sim.setObjectQuaternion(targetHandle, -1, dispenseQuat)

    -- 2. Closed-Loop Sensor & Dual-Threshold Safety Watchdog [0.70 ud, 1.60 ud] (1 ud = 700 mm)
    processedCount = 0
    moduleLen = 0.355          -- VDA 355 module length = 355 mm
    pitchUnit = 0.700          -- 1.00 unit pitch = 700 mm center-to-center (345 mm nominal edge gap)
    minPitchUd = 0.70          -- Minimum allowed center-to-center pitch = 0.70 ud (490 mm)
    maxPitchUd = 1.60          -- Maximum allowed center-to-center pitch = 1.60 ud (1,120 mm)
    minEdgeGap = (minPitchUd * pitchUnit) - moduleLen          -- 0.135 m (135 mm) minimum clear gap
    maxStartupScan = maxPitchUd * pitchUnit                    -- 1.120 m (1.60 ud) to fetch upstream Module 1
    maxEmptyGap = (maxPitchUd * pitchUnit) - (moduleLen / 2.0) -- + 0.1775 m sensor clear = 1.120 m (1.60 ud)
    indexSpeed = 0.200         -- 200 mm/s belt speed
    conveyorVel = 0.0
    lineState = "STARTUP_CHECK"
    indexPhase = "SCAN_INCOMING"
    beltTravel = 0.0
    dischargeTravel = 0.0
    settleTimer = 0.0
    standbyTimer = 0.0
    segIdx = 1
    segDist = 0.0
    completed = false

    if conveyorHandle then
        sim.writeCustomTableData(conveyorHandle, '__ctrl__', {vel = 0.0})
    end

    -- 3. Attach one 6 mm blue sealant bead drawing object per module
    beadHandles = {}
    for m = 1, #moduleHandles do
        beadHandles[m] = sim.addDrawingObject(sim.drawing_spherepts, 0.006, 0.0, moduleHandles[m], 5000, {0.1, 0.6, 1.0})
    end

    -- 4. Initialize CSV Data Logger
    local sceneDir = sim.getStringParam(sim.stringparam_scene_path)
    if sceneDir == nil or sceneDir == "" then
        sceneDir = "."
    end
    csvPath = sceneDir .. "/VDA355_Conveyor_Log.csv"
    csvFile = io.open(csvPath, "w")
    if csvFile then
        csvFile:write("Time_s,Module_ID,Part_Sensor,Line_State,Stage,Conveyor_Vel_mm_s,TCP_X_mm,TCP_Y_mm,TCP_Z_mm,TCP_Speed_mm_s,Joint1_deg,Joint2_deg,Joint3_deg,Joint4_deg,Joint5_deg,Joint6_deg\n")
    end

    prevTipPos = {homePos[1], homePos[2], homePos[3]}
    prevTime = sim.getSimulationTime()
    sim.addLog(sim.verbosity_scriptinfos, string.format("[VDA355-V3.7] 700mm-Pitch Dual-Watchdog [%.2f-%.2f ud] Initialized (%d modules).", minPitchUd, maxPitchUd, #moduleHandles))
end

function checkStationSensor()
    if sensorHandle then
        local ok, res, dist, pt, detectedObj = pcall(sim.readProximitySensor, sensorHandle)
        if ok and res and res > 0 then
            local validObj = (detectedObj and detectedObj ~= -1) and detectedObj or nil
            return true, validObj, dist or 0.0
        end
        return false, nil, 0.0
    end
    for i = 1, #moduleHandles do
        local pos = sim.getObjectPosition(moduleHandles[i], -1)
        if math.abs(pos[2]) <= 0.1775 then
            return true, moduleHandles[i], 0.1145
        end
    end
    return false, nil, 0.0
end

function getNearestUpstreamModule()
    local bestHandle = nil
    local bestY = -1e9
    for i = 1, #moduleHandles do
        local pos = sim.getObjectPosition(moduleHandles[i], -1)
        if pos[2] <= 0.020 and pos[2] > bestY then
            bestY = pos[2]
            bestHandle = moduleHandles[i]
        end
    end
    return bestHandle, bestY
end

function buildSegmentsForModule(modHandle)
    local modPos = sim.getObjectPosition(modHandle, -1)
    local cx = modPos[1]
    local cy = modPos[2]
    local halfW = 0.151 / 2.0
    local halfL = moduleLen / 2.0
    local hoverZ = baseZ + 0.300
    local dispZ = baseZ + 0.250

    local c1 = {cx - halfW, cy - halfL, dispZ}
    local c2 = {cx + halfW, cy - halfL, dispZ}
    local c3 = {cx + halfW, cy + halfL, dispZ}
    local c4 = {cx - halfW, cy + halfL, dispZ}
    local hoverStart = {cx - halfW, cy - halfL, hoverZ}

    return {
        {name = "Stage1_Approach",  p1 = homePos,    p2 = hoverStart, speed = 0.250, dispense = false, label = "Corner 1 (Hover)"},
        {name = "Stage2_Engage",    p1 = hoverStart, p2 = c1,         speed = 0.050, dispense = false, label = "Corner 1 (Start)"},
        {name = "Stage3_Dispense1", p1 = c1,         p2 = c2,         speed = 0.100, dispense = true,  label = "Corner 2"},
        {name = "Stage3_Dispense2", p1 = c2,         p2 = c3,         speed = 0.100, dispense = true,  label = "Corner 3"},
        {name = "Stage3_Dispense3", p1 = c3,         p2 = c4,         speed = 0.100, dispense = true,  label = "Corner 4"},
        {name = "Stage3_Dispense4", p1 = c4,         p2 = c1,         speed = 0.100, dispense = true,  label = "Corner 1 (End)"},
        {name = "Stage4_Retract",   p1 = c1,         p2 = hoverStart, speed = 0.050, dispense = false, label = nil},
        {name = "Stage4_Home",      p1 = hoverStart, p2 = homePos,    speed = 0.250, dispense = false, label = nil}
    }
end

local function setConveyorVel(v)
    conveyorVel = v
    if conveyorHandle then
        sim.writeCustomTableData(conveyorHandle, '__ctrl__', {vel = v})
    end
end

local function cross3(a, b)
    return {
        a[2]*b[3] - a[3]*b[2],
        a[3]*b[1] - a[1]*b[3],
        a[1]*b[2] - a[2]*b[1]
    }
end

local function dist3(a, b)
    local dx = b[1] - a[1]
    local dy = b[2] - a[2]
    local dz = b[3] - a[3]
    return math.sqrt(dx*dx + dy*dy + dz*dz)
end

local function lerp3(a, b, t)
    return {
        a[1] + t * (b[1] - a[1]),
        a[2] + t * (b[2] - a[2]),
        a[3] + t * (b[3] - a[3])
    }
end

local function solve6x6(A, e)
    local M = {}
    for r = 1, 6 do
        M[r] = {A[r][1], A[r][2], A[r][3], A[r][4], A[r][5], A[r][6], e[r]}
    end

    for col = 1, 6 do
        local pivot = col
        local maxVal = math.abs(M[col][col])
        for r = col + 1, 6 do
            if math.abs(M[r][col]) > maxVal then
                maxVal = math.abs(M[r][col])
                pivot = r
            end
        end
        M[col], M[pivot] = M[pivot], M[col]

        local div = M[col][col]
        if math.abs(div) > 1e-12 then
            for c = col, 7 do
                M[col][c] = M[col][c] / div
            end
            for r = 1, 6 do
                if r ~= col then
                    local factor = M[r][col]
                    for c = col, 7 do
                        M[r][c] = M[r][c] - factor * M[col][c]
                    end
                end
            end
        end
    end

    return {M[1][7], M[2][7], M[3][7], M[4][7], M[5][7], M[6][7]}
end

local function solveDLS(damping, maxIter)
    local lambda2 = damping * damping
    local tarM = sim.getObjectMatrix(targetHandle, -1)
    local tarP = {tarM[4], tarM[8], tarM[12]}
    local tarX = {tarM[1], tarM[5], tarM[9]}
    local tarY = {tarM[2], tarM[6], tarM[10]}
    local tarZ = {tarM[3], tarM[7], tarM[11]}

    for iter = 1, maxIter do
        local tipM = sim.getObjectMatrix(tipHandle, -1)
        local tipP = {tipM[4], tipM[8], tipM[12]}
        local tipX = {tipM[1], tipM[5], tipM[9]}
        local tipY = {tipM[2], tipM[6], tipM[10]}
        local tipZ = {tipM[3], tipM[7], tipM[11]}

        local cx = cross3(tipX, tarX)
        local cy = cross3(tipY, tarY)
        local cz = cross3(tipZ, tarZ)
        local err = {
            tarP[1] - tipP[1],
            tarP[2] - tipP[2],
            tarP[3] - tipP[3],
            0.5 * (cx[1] + cy[1] + cz[1]),
            0.5 * (cx[2] + cy[2] + cz[2]),
            0.5 * (cx[3] + cy[3] + cz[3])
        }

        local posErrNorm = math.sqrt(err[1]^2 + err[2]^2 + err[3]^2)
        local oriErrNorm = math.sqrt(err[4]^2 + err[5]^2 + err[6]^2)
        if posErrNorm < 1e-5 and oriErrNorm < 1e-4 then
            break
        end

        local J = {{}, {}, {}, {}, {}, {}}
        for i = 1, 6 do
            local jm = sim.getObjectMatrix(joints[i], -1)
            local zAxis = {jm[3], jm[7], jm[11]}
            local rVec = {tipP[1] - jm[4], tipP[2] - jm[8], tipP[3] - jm[12]}
            local jv = cross3(zAxis, rVec)
            J[1][i] = jv[1]
            J[2][i] = jv[2]
            J[3][i] = jv[3]
            J[4][i] = zAxis[1]
            J[5][i] = zAxis[2]
            J[6][i] = zAxis[3]
        end

        local A = {}
        for r = 1, 6 do
            A[r] = {}
            for c = 1, 6 do
                local sum = 0.0
                for k = 1, 6 do
                    sum = sum + J[r][k] * J[c][k]
                end
                if r == c then
                    sum = sum + lambda2
                end
                A[r][c] = sum
            end
        end

        local y = solve6x6(A, err)

        for i = 1, 6 do
            local dq = 0.0
            for r = 1, 6 do
                dq = dq + J[r][i] * y[r]
            end
            dq = math.max(-0.05, math.min(0.05, dq))
            local qNew = sim.getJointPosition(joints[i]) + dq
            sim.setJointPosition(joints[i], qNew)
        end
    end
end

local function getJointDeg()
    local q = {}
    for i = 1, 6 do
        q[i] = math.deg(sim.getJointPosition(joints[i]))
    end
    return q
end

function sysCall_actuation()
    if completed then return end

    local dt = sim.getSimulationTimeStep()

    if lineState == "STARTUP_CHECK" then
        setConveyorVel(0.0)
        settleTimer = settleTimer + dt
        if settleTimer >= 0.10 then
            local present, detectedHandle, dist = checkStationSensor()
            local targetMod = detectedHandle or getNearestUpstreamModule()
            if present and targetMod then
                processedCount = 1
                local modPos = sim.getObjectPosition(targetMod, -1)
                segments = buildSegmentsForModule(targetMod)
                lineState = "DISPENSE"
                segIdx = 1
                segDist = 0.0
                sim.addLog(sim.verbosity_scriptinfos, string.format("[VDA355-V3.7] Sensor = 1 | Module 1 at (X=%.1f, Y=%.1f) mm -> Dispensing...", modPos[1]*1000.0, modPos[2]*1000.0))
            else
                lineState = "INFEED_START"
                beltTravel = 0.0
                sim.addLog(sim.verbosity_scriptinfos, "[VDA355-V3.7] Sensor = 0 at start -> Feeding upstream Module 1 to station...")
            end
        end
        return

    elseif lineState == "INFEED_START" then
        setConveyorVel(indexSpeed)
        local present, detectedHandle = checkStationSensor()
        local targetMod = detectedHandle or getNearestUpstreamModule()
        if present and targetMod then
            local modPos = sim.getObjectPosition(targetMod, -1)
            if modPos[2] >= -0.005 then
                setConveyorVel(0.0)
                lineState = "SETTLE"
                settleTimer = 0.0
            end
        else
            beltTravel = beltTravel + indexSpeed * dt
            if beltTravel >= maxStartupScan then
                setConveyorVel(0.0)
                lineState = "STANDBY"
                standbyTimer = 0.0
                sim.addLog(sim.verbosity_scriptinfos, "[Safety Watchdog - EMPTY] No module arrived during startup scan ? Conveyor stopped.")
            end
        end
        return

    elseif lineState == "INDEX" then
        setConveyorVel(indexSpeed)
        dischargeTravel = dischargeTravel + indexSpeed * dt
        local present, detectedHandle = checkStationSensor()

        if indexPhase == "CLEAR_CURRENT" then
            if not present then
                indexPhase = "SCAN_INCOMING"
                beltTravel = 0.0
            end
        elseif indexPhase == "SCAN_INCOMING" then
            if present then
                -- Minimum-spacing jam safeguard (< 0.70 ud center pitch / < 135 mm edge gap)
                if beltTravel < minEdgeGap then
                    setConveyorVel(0.0)
                    lineState = "STANDBY"
                    standbyTimer = 0.0
                    local actualPitchUd = (beltTravel + moduleLen) / pitchUnit
                    sim.addLog(sim.verbosity_scriptinfos, string.format("[Safety Watchdog - JAM] Module spacing %.2f ud (%.0f mm gap < %.0f mm min) ? Conveyor & Robot halted to prevent collision.", actualPitchUd, beltTravel*1000.0, minEdgeGap*1000.0))
                    return
                end
                local targetMod = detectedHandle or getNearestUpstreamModule()
                if targetMod then
                    local modPos = sim.getObjectPosition(targetMod, -1)
                    if modPos[2] >= -0.005 then
                        setConveyorVel(0.0)
                        lineState = "SETTLE"
                        settleTimer = 0.0
                    end
                end
            else
                beltTravel = beltTravel + indexSpeed * dt
                if beltTravel >= maxEmptyGap then
                    setConveyorVel(0.0)
                    lineState = "STANDBY"
                    standbyTimer = 0.0
                    local unitsMoved = dischargeTravel / pitchUnit
                    sim.addLog(sim.verbosity_scriptinfos, string.format("[Safety Watchdog - EMPTY] Sensor = 0 after %.2f unit pitches (%.0f mm) ? Conveyor stopped automatically. Robot holding at Home.", unitsMoved, dischargeTravel*1000.0))
                end
            end
        end
        return

    elseif lineState == "SETTLE" then
        setConveyorVel(0.0)
        settleTimer = settleTimer + dt
        if settleTimer >= 0.25 then
            local present, detectedHandle, dist = checkStationSensor()
            local targetMod = detectedHandle or getNearestUpstreamModule()
            if present and targetMod then
                processedCount = processedCount + 1
                local modPos = sim.getObjectPosition(targetMod, -1)
                segments = buildSegmentsForModule(targetMod)
                lineState = "DISPENSE"
                segIdx = 1
                segDist = 0.0
                sim.addLog(sim.verbosity_scriptinfos, string.format("[VDA355-V3.7] Sensor = 1 | Module %d centered at (X=%.1f, Y=%.1f) mm -> Dispensing...", processedCount, modPos[1]*1000.0, modPos[2]*1000.0))
            else
                lineState = "STANDBY"
                standbyTimer = 0.0
            end
        end
        return

    elseif lineState == "STANDBY" then
        setConveyorVel(0.0)
        standbyTimer = standbyTimer + dt
        if standbyTimer >= 1.0 then
            completed = true
            local totalT = sim.getSimulationTime()
            local activeT = math.max(0.0, totalT - 1.10)
            local taktT = (processedCount > 0) and (activeT / processedCount) or 0.0
            local lineThroughput = (taktT > 0) and (3600.0 / taktT) or 0.0
            sim.addLog(sim.verbosity_scriptinfos, string.format("[VDA355-V3.7] %d-Module Batch Complete! Active Batch Time = %.2f s | Avg Takt = %.2f s/mod | Line Throughput = %.1f modules/hr", processedCount, activeT, taktT, lineThroughput))
            sim.pauseSimulation()
        end
        return
    end

    -- lineState == "DISPENSE"
    setConveyorVel(0.0)
    local seg = segments[segIdx]
    local segLen = dist3(seg.p1, seg.p2)

    segDist = segDist + seg.speed * dt
    local alpha = 1.0
    if segLen > 1e-6 then
        alpha = math.min(1.0, segDist / segLen)
    end

    local nextPos = lerp3(seg.p1, seg.p2, alpha)
    sim.setObjectPosition(targetHandle, -1, nextPos)
    sim.setObjectQuaternion(targetHandle, -1, dispenseQuat)
    solveDLS(0.03, 50)

    local tipPos = sim.getObjectPosition(tipHandle, -1)
    local beadIdx = math.min(processedCount, #beadHandles)
    if seg.dispense and beadIdx >= 1 and beadHandles[beadIdx] then
        sim.addDrawingObjectItem(beadHandles[beadIdx], tipPos)
    end

    if alpha >= 1.0 then
        if seg.label and processedCount == 1 then
            local q = getJointDeg()
            local msg = string.format("[Mod1 | %s] TCP=(%.1f, %.1f, %.1f) mm | J1=%.2f, J2=%.2f, J3=%.2f, J4=%.2f, J5=%.2f, J6=%.2f deg",
                seg.label, tipPos[1]*1000, tipPos[2]*1000, tipPos[3]*1000, q[1], q[2], q[3], q[4], q[5], q[6])
            sim.addLog(sim.verbosity_scriptinfos, msg)
        end
        segIdx = segIdx + 1
        segDist = 0.0
        if segIdx > #segments then
            sim.addLog(sim.verbosity_scriptinfos, string.format("[VDA355-V3.7] Module %d Dispensing Complete at t = %.2f s.", processedCount, sim.getSimulationTime()))
            lineState = "INDEX"
            indexPhase = "CLEAR_CURRENT"
            beltTravel = 0.0
            dischargeTravel = 0.0
            setConveyorVel(indexSpeed)
        end
    end
end

function sysCall_sensing()
    if completed then return end

    local tNow = sim.getSimulationTime()
    local tipPos = sim.getObjectPosition(tipHandle, -1)
    local dtActual = tNow - prevTime
    local speedMmS = 0.0
    if dtActual > 1e-6 then
        speedMmS = (dist3(tipPos, prevTipPos) / dtActual) * 1000.0
    end

    local present = checkStationSensor()
    local sensorBit = present and 1 or 0
    local stageName = (lineState == "DISPENSE") and segments[math.min(segIdx, #segments)].name or ("State_" .. lineState .. "_" .. indexPhase)
    local q = getJointDeg()

    if csvFile then
        csvFile:write(string.format("%.4f,%d,%d,%s,%s,%.1f,%.3f,%.3f,%.3f,%.3f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n",
            tNow, math.max(1, processedCount), sensorBit, lineState, stageName, conveyorVel * 1000.0,
            tipPos[1]*1000.0, tipPos[2]*1000.0, tipPos[3]*1000.0,
            speedMmS,
            q[1], q[2], q[3], q[4], q[5], q[6]))
    end

    prevTipPos = {tipPos[1], tipPos[2], tipPos[3]}
    prevTime = tNow
end

function sysCall_cleanup()
    setConveyorVel(0.0)
    if csvFile then
        csvFile:close()
    end
end