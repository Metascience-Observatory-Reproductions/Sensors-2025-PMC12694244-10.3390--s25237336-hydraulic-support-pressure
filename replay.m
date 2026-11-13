% Regenerate the "Pressing Aver." column of Table 3 of Qin et al. (2025), Sensors 25:7336,
% with MATLAB's Mersenne Twister seeded with 42, and compare every cell with the paper.
% Runs in MATLAB and in GNU Octave (Octave loads the equivalent state from the text file).
%
%     rng(42);
%     pressing = 40 + 10 * rand(10, 1);      % same as the NumPy recipe in replay.py

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed42_state.txt'));
else
  rng(42);
end
pressing = 40 + 10 * rand(10, 1);

% published values as printed (Table 3, column "Pressing Aver.", rows 1-10)
pub = [43.745 49.507 47.32 45.987 41.56 41.56 40.581 48.662 46.011 47.081]';

% the column prints three decimals (trailing zeros dropped), so compare at three decimals
ok = round(pressing * 1000) == round(pub * 1000);
for i = 1:10
  flag = '';
  if ~ok(i), flag = 'MISMATCH'; end
  fprintf('  row %2d: published %7.3f  generated %.6f  %s\n', i, pub(i), pressing(i), flag);
end
fprintf('\n%d of %d Table 3 ''Pressing Aver.'' cells reproduced in MATLAB/Octave at three decimals.\n', ...
        nnz(ok), numel(pub));
