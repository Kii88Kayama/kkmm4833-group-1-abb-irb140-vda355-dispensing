% IRB140_FK_IK_Verification.m  (Member 2: FK/IK verification)
clear; clc; format short g

d1 = 352; a1 = 70; a2 = 360; d4 = 380; d6 = 65 + 150;   % mm
d     = [d1 0 0 d4 0 d6];
a     = [a1 a2 0 0 0 0];
alpha = [-pi/2 0 -pi/2 pi/2 -pi/2 0];
offset = [0 -pi/2 0 0 0 0];                            % theta = q + offset
qmin = [-180  -90 -230 -200 -115 -400];                % deg
qmax = [ 180  110   50  200  115  400];

% Nozzle pointing straight down. x6 = world +X (check yaw against CoppeliaSim)
R06 = [1 0 0; 0 -1 0; 0 0 -1];

names = {'Corner 1','Corner 2','Corner 3','Corner 4'};
P = [424.5 -183.4 250;
     575.5 -183.4 250;
     575.5  171.6 250;
     424.5  171.6 250];

Q = zeros(4,6); err = zeros(4,1); Rerr = zeros(4,1);
for k = 1:4
    q = ik_down(P(k,:), d, a, alpha, offset, R06);

    % FK check
    T = eye(4);
    for i = 1:6
        T = T * dh_matrix(q(i) + offset(i), d(i), a(i), alpha(i));
    end
    Q(k,:)  = rad2deg(q);
    err(k)  = norm(T(1:3,4) - P(k,:)');
    Rerr(k) = norm(T(1:3,1:3) - R06);
    assert(all(Q(k,:) >= qmin & Q(k,:) <= qmax), 'Joint limit exceeded');
end

disp('Joint angles (deg): rows = Corner 1-4, columns = J1-J6'); disp(Q)
for k = 1:4
    fprintf('%s: position error = %.2e mm, orientation error = %.2e\n', names{k}, err(k), Rerr(k));
end

%% Comparison with CoppeliaSim (Console_Log_Scenario1_Standard.txt)
% Logged [J1..J6] in deg at Corner 1-4
Qsim = [-27.29   1.57 -28.13 0 -63.44 -27.29;
        -19.91 -19.37  -3.82 0 -66.81 -19.91;
         18.71 -18.80  -4.58 0 -66.62  18.71;
         25.76   2.42 -28.95 0 -63.48  25.76];
sgn  = [1 -1 -1 1 -1 1];      % J2, J3, J5 positive direction is opposite in the scene
base = [69 0 -77];             % mm, joint 1 offset measured in V4_Standard.ttt
Qcmp = zeros(4,6);
for k = 1:4
    Qcmp(k,:) = sgn .* rad2deg(ik_down(P(k,:) - base, d, a, alpha, offset, R06));
end
disp('MATLAB (scene convention), deg'); disp(Qcmp)
disp('Difference MATLAB - CoppeliaSim, deg'); disp(Qcmp - Qsim)
fprintf('Max joint difference = %.3f deg\n', max(abs(Qcmp(:) - Qsim(:))));

function q = ik_down(p, d, a, alpha, offset, R06)
% Analytical decoupled IK, nozzle pointing down. Returns q in rad.
    a1 = a(1); a2 = a(2); d1 = d(1); d4 = d(4); d6 = d(6);
    % Position sub-problem
    Pw = p(:) - d6 * R06(:,3);
    q1 = atan2(Pw(2), Pw(1));
    r  = hypot(Pw(1), Pw(2)) - a1;
    s  = Pw(3) - d1;
    cb = (r^2 + s^2 - a2^2 - d4^2) / (2*a2*d4);
    assert(abs(cb) <= 1, 'Target out of reach');
    beta = acos(cb);
    q2 = atan2(r, s) - atan2(d4*sin(beta), a2 + d4*cos(beta));
    q3 = beta - pi/2;

    % Orientation sub-problem
    q123 = [q1 q2 q3];
    T03 = eye(4);
    for i = 1:3
        T03 = T03 * dh_matrix(q123(i) + offset(i), d(i), a(i), alpha(i));
    end
    M  = T03(1:3,1:3)' * R06;
    q5 = atan2(hypot(M(1,3), M(2,3)), M(3,3));
    q4 = atan2(-M(2,3), -M(1,3));
    q6 = atan2(-M(3,2), M(3,1));
    q  = [q123 q4 q5 q6];
    q(abs(q) < 1e-12) = 0;                              % remove -0 noise

end

function T = dh_matrix(theta, d, a, alpha)
    T = [cos(theta) -sin(theta)*cos(alpha)  sin(theta)*sin(alpha) a*cos(theta);
         sin(theta)  cos(theta)*cos(alpha) -cos(theta)*sin(alpha) a*sin(theta);
         0           sin(alpha)             cos(alpha)            d;
         0           0                      0                     1];
end
