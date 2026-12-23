"""pad.py NAME MODE COMMAND...: one player's controls, for its own session only.
Logs every call with its output and seconds. Blind players get buttons and screenshots, nothing else."""
import datetime, os, re, subprocess, sys, time

name, mode, cmds = sys.argv[1], sys.argv[2], sys.argv[3:]
HOME = f'/home/user/players/{name}'
ROOT = open(HOME + '/root').read().strip() if os.path.exists(HOME + '/root') else '/home/user/PokemonReclamation'
BLIND = {'press', 'frames', 'walk'}
FULL = BLIND | set('look map goto text b fight auto switch ball use buy teach hold take pick travel lead slide '
                   'save run grind bag mash wait shot state learn'.split())
allowed = BLIND if mode == 'blind' else FULL
bad = [c for c in cmds if not c.split() or c.split()[0].lower() not in allowed]
if bad or not cmds:
    sys.exit(f'not available: {bad}. You can use: {", ".join(sorted(allowed))}')
if mode == 'blind':
    argv = ['tools/reclamation.py', 'emu', 'run', name, *cmds, '--quiet', '--shot']
else:
    argv = ['tools/reclamation.py', 'py', 'tools/play.py', name, *cmds]
began = os.path.join(HOME, 'began')
if not os.path.exists(began):
    open(began, 'w').write(str(time.time()))
t = time.time()
r = subprocess.run(argv, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
out = '\n'.join(l for l in r.stdout.splitlines() if 'UV_NATIVE_TLS' not in l)
if mode == 'blind' and r.returncode == 0:
    out = '\n'.join(re.findall(r'\S+\.png', out))          # the screenshot only: no map names or coordinates
with open(os.path.join(HOME, 'commands.log'), 'a') as f:
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%FT%TZ')
    f.write(f'### {now} took {time.time() - t:.2f}s\n$ {" | ".join(cmds)}\n{out}\n\n')
print(out)
print(f'[{(time.time() - float(open(began).read())) / 60:.0f} min played]')
