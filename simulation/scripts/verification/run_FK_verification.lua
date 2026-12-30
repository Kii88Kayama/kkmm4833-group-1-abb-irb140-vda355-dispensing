local base = sim.getObject('/IRB140')
local jt = sim.sceneobject_joint or sim.object_joint_type
local dt = sim.sceneobject_dummy or sim.object_dummy_type
local joints = sim.getObjectsInTree(base, jt, 0)

local tip = -1
for _, h in ipairs(sim.getObjectsInTree(base, dt, 0)) do
    if string.lower(sim.getObjectAlias(h)):find('tip') then tip = h; break end
end
assert(tip ~= -1, "Could not find 'tip' dummy under /IRB140")

local corners = {
    {name='Corner 1 (Start)', q={-27.29,   1.57, -28.13, 0.00, -63.44, -27.29}, exp={424.5, -183.4, 250.0}},
    {name='Corner 2',         q={-19.91, -19.37,  -3.82, 0.00, -66.81, -19.91}, exp={575.5, -183.4, 250.0}},
    {name='Corner 3',         q={ 18.71, -18.80,  -4.58, 0.00, -66.62,  18.71}, exp={575.5,  171.6, 250.0}},
    {name='Corner 4',         q={ 25.76,   2.42, -28.95, 0.00, -63.48,  25.76}, exp={424.5,  171.6, 250.0}},
}

print('================ FORWARD KINEMATICS (T_0^6) ================')
for _, c in ipairs(corners) do
    for i = 1, 6 do sim.setJointPosition(joints[i], math.rad(c.q[i])) end
    local m = sim.getObjectMatrix(tip, -1) -- World frame (matches CSV & Console Log)
    local px, py, pz = m[4]*1000, m[8]*1000, m[12]*1000
    local err = math.sqrt((px-c.exp[1])^2 + (py-c.exp[2])^2 + (pz-c.exp[3])^2)
    print(string.format([[
--- %s ---
Input Joints (deg): [%.2f, %.2f, %.2f, %.2f, %.2f, %.2f]
T_world^tip (meters):
  [ %8.4f  %8.4f  %8.4f | %8.5f ]
  [ %8.4f  %8.4f  %8.4f | %8.5f ]
  [ %8.4f  %8.4f  %8.4f | %8.5f ]
  [   0.0000    0.0000    0.0000 |  1.00000 ]
FK World TCP = (%.2f, %.2f, %.2f) mm | Expected = (%.1f, %.1f, %.1f) mm | Err = %.3f mm
DH-Frame TCP (rel. J1) = (%.2f, %.2f, %.2f) mm]],
        c.name, c.q[1],c.q[2],c.q[3],c.q[4],c.q[5],c.q[6],
        m[1],m[2],m[3],m[4], m[5],m[6],m[7],m[8], m[9],m[10],m[11],m[12],
        px, py, pz, c.exp[1], c.exp[2], c.exp[3], err,
        px - 69.0, py, pz + 77.1))
end