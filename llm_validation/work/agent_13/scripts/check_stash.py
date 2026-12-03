# stdlib-only: builds a throwaway repo under ./_tmp_repo, makes 3 stashes, prints git outputs
import subprocess,os,tempfile
d=tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(__file__)))
def g(*a):
    r=subprocess.run(['git']+list(a),cwd=d,capture_output=True,text=True,env=dict(os.environ,GIT_AUTHOR_NAME='a',GIT_AUTHOR_EMAIL='a@a',GIT_COMMITTER_NAME='a',GIT_COMMITTER_EMAIL='a@a',GIT_CONFIG_GLOBAL='/dev/null'))
    return r.stdout.strip()
g('init','-q');open(d+'/f','w').write('0');g('add','f');g('commit','-qm','c')
for i in range(1,4):
    open(d+'/f','w').write(str(i));g('stash','-q')
print('count',g('rev-list','--walk-reflogs','--ignore-missing','--count','refs/stash'))
print('count skip1',g('rev-list','--walk-reflogs','--ignore-missing','--count','--skip','1','refs/stash'))
print('oldest',g('log','--walk-reflogs','--pretty=%gd','refs/stash').splitlines()[-1])
print('apply oldest rc ok', g('stash','list','--format=%gd').splitlines())
print('count noignore',g('rev-list','--walk-reflogs','--count','refs/stash'))
print('wc',len(g('stash','list').splitlines()))
print('list fmt last',g('stash','list','--format=%gd').splitlines()[-1])
print('head1',g('log','--walk-reflogs','--pretty=%gd','refs/stash').splitlines()[0])
r=subprocess.run(['git','stash','apply','2'],cwd=d,capture_output=True,text=True);print('apply plain 2 rc',r.returncode)
print('file after apply 2 =',open(d+'/f').read())
import shutil;shutil.rmtree(d)
