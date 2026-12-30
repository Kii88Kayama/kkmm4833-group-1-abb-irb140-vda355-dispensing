local simIK = require('simIK')
local base = sim.getObject('/IRB140')
local jt = sim.sceneobject_joint or sim.object_joint_type
local dt = sim.sceneobject_dummy or sim.object_dummy_type
local joints = sim.getObjectsInTree(base, jt, 0)

local tip, target = -1, -1
for _, h in ipairs(sim.getObjectsInTree(base, dt, 0)) do
    if string.lower(sim.getObjectAlias(h)):find('tip') then tip = h; break end
end
for _, h in ipairs(sim.getObjectsInTree(sim.handle_scene, dt, 0)) do
    if string.lower(sim.getObjectAlias(h)):find('target') then target = h; break end
end
assert(tip ~= -1 and target ~= -1, "Could not find 'tip' or 'target' dummy")

-- Reset to V4 Home pose (downward vertical nozzle) and capture reference orientation
local qHome = {0, 0, 0, 0, -90, 0}
for i = 1, 6 do sim.setJointPosition(joints[i], math.rad(qHome[i])) end
local refPose = sim.getObjectPose(tip, -1)

-- Logged Module 1 corners (centered at Y = -5.9 mm) + Nominal centered corners (Y = 0.0 mm)
local targets = {
    {name='Mod1 Corner 1',    xyz={424.5, -183.4, 250.0}},
    {name='Mod1 Corner 2',    xyz={575.5, -183.4, 250.0}},
    {name='Mod1 Corner 3',    xyz={575.5,  171.6, 250.0}},
    {name='Mod1 Corner 4',    xyz={424.5,  171.6, 250.0}},
    {name='Nominal Corner 1', xyz={424.5, -177.5, 250.0}},
    {name='Nominal Corner 2', xyz={575.5, -177.5, 250.0}},
    {name='Nominal Corner 3', xyz={575.5,  177.5, 250.0}},
    {name='Nominal Corner 4', xyz={424.5,  177.5, 250.0}},
}

local ikEnv = simIK.createEnvironment()
local ikGroup = simIK.createGroup(ikEnv)
simIK.setGroupCalculation(ikEnv, ikGroup, simIK.method_damped_least_squares, 0.03, 50)
simIK.addElementFromScene(ikEnv, ikGroup, base, tip, target, simIK.constraint_pose)

print('================ INVERSE KINEMATICS (simIK DLS) ================')
for _, t in ipairs(targets) do
    local tgtPose = {t.xyz[1]/1000, t.xyz[2]/1000, t.xyz[3]/1000,
                     refPose[4], refPose[5], refPose[6], refPose[7]}
    sim.setObjectPose(target, tgtPose, -1)
    simIK.handleGroup(ikEnv, ikGroup, {syncWorlds = true})

    local q = {}
    for i = 1, 6 do q[i] = math.deg(sim.getJointPosition(joints[i])) end
    local p = sim.getObjectPosition(tip, -1)
    local fx, fy, fz = p[1]*1000, p[2]*1000, p[3]*1000
    local err = math.sqrt((fx-t.xyz[1])^2 + (fy-t.xyz[2])^2 + (fz-t.xyz[3])^2)

    print(string.format(
        '%s | Target=(%.1f, %.1f, %.1f) mm | IK=[%.2f, %.2f, %.2f, %.2f, %.2f, %.2f] deg | FK=(%.3f, %.3f, %.3f) mm | Err=%.4f mm',
        t.name, t.xyz[1], t.xyz[2], t.xyz[3],
        q[1], q[2], q[3], q[4], q[5], q[6],
        fx, fy, fz, err))
end

simIK.eraseEnvironment(ikEnv)