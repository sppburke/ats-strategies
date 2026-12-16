"""Run earlier installation cases, then exercise the current generated jobs and compile steps."""
from common import *
exec((ROOT/'tests_i116/test_install.py').read_text())
from unittest.mock import patch
import contextlib
import io
import types

def wrapper():
    with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as path:
        d=Path(path)
        # Same installer steps, replacing only paths, completed compile wait and transports.
        s=(H/'install_next/install_next.sh').read_text()
        steps=s[s.index('if step 5 '):s.index('if step 7 ')]
        common=s[s.index('job_ok()'):s.index('. "$H/guard_clear.sh"')]
        (d/'job.sh').write_text("printf 'compiled: Custom.dll rewritten\\n[exit 0]\\n'\n")
        (d/'run.sh').write_text(f"""case $1 in *05_strings.ps1) echo 'new text: True';; *dll.ps1) echo '{"a"*64}  dll';; *) exit 9;; esac""")
        (d/'box_ps.sh').write_text("echo 'dll module version id: "+G+"'")
        test=d/'install.sh'
        setup='''set -uCo pipefail
T=$PWD H=$PWD D=$PWD S=$PWD U=$PWD I=$1 CHECK=test
guard_clear() { true; }
M() { cat; }
say() { echo "$*"; }
stop() { echo "STOP $*"; exit 9; }
'''
        test.write_text(setup+common+steps.replace('timeout 60 tail -f /dev/null','true'))
        paper=d/'expected_dll_sha256.txt'
        for artifact in ['05_strings.ps1','05_dll_raw.txt','05_dll.txt','05_mvid_raw.txt','05_mvid.txt','06_expected_before.txt','control']:
            i=d/artifact.replace('.','_')
            i.mkdir()
            paper.write_text('prior\n')
            if artifact!='control': (i/artifact).write_text('dll module version id: '+G+'\n' if 'mvid' in artifact else 'b'*64+'\n')
            result=subprocess.run(['bash',test,i],cwd=d,capture_output=True,text=True)
            assert result.returncode==(0 if artifact=='control' else 9), (artifact,result.stdout,result.stderr)
            assert paper.read_text()==('a'*64+'\n' if artifact=='control' else 'prior\n')
        print('F9 installer steps 5-6 stale scripts, raw and derived captures, backup and clean control PASS')
wrapper()

def ui(mode,fault,removal=None):
    modules={k:types.ModuleType(k) for k in ('ntui','win32gui','comtypes','comtypes.gen','comtypes.gen.UIAutomationClient')}
    modules['comtypes.gen.UIAutomationClient'].IUIAutomationElement3=object
    calls=[]
    content=['FastEval50K v37, module test']
    foreground=[7]
    def obj(h,title,kind):
        return Obj(element_info=Obj(control_type=kind,automation_id='',runtime_id=(h,),name=title,class_name=kind),
                   handle=h,is_enabled=lambda:True,is_visible=lambda:True,window_text=lambda:title,process_id=lambda:10,
                   iface_window=Obj(CurrentIsModal=False))
    output=obj(7,'NinjaScript Output','Window')
    tab=obj(30,'Output 1','TabItem')
    tab.is_selected=lambda:True
    editor=obj(31,'','Edit')
    editor.element_info.automation_id='syntaxEditor'
    item=obj(33,'Clear' if mode=='clear' else 'Remove','MenuItem')
    popup=obj(8,'','Pane')
    popup.descendants=lambda **k:[item]
    changed=obj(9,'Order Confirmation','Window')
    changed.iface_window.CurrentIsModal=True
    ws=[output]
    def show():
        calls.append('menu')
        ws.append(popup)
        if fault=='modal': ws.append(changed)
        if fault=='foreground': foreground[0]=11
    def invoke():
        calls.append('invoke')
        ws.remove(popup)
        content[0]=''
        if fault=='uncertain':
            ws.append(changed)
            raise RuntimeError('may have landed')
        if fault=='dialog': ws.append(changed)
    def read(n):
        if fault=='during_read': ws.append(changed)
        return content[0]
    editor.iface_text=Obj(DocumentRange=Obj(GetText=read))
    editor.element_info.element=Obj(QueryInterface=lambda _:Obj(ShowContextMenu=show))
    item.iface_invoke=Obj(Invoke=invoke)
    output.descendants=lambda control_type:{'TabItem':[tab],'Edit':[editor]}[control_type]
    nt=modules['ntui']
    nt.nt_pid=lambda:10
    nt.nt_windows=lambda _:ws
    nt.handle=lambda w:w.handle
    gui=modules['win32gui']
    gui.SetForegroundWindow=lambda h:None
    gui.GetForegroundWindow=lambda:foreground[0]
    gui.GetWindow=lambda h,k:111 if fault=='foreign' else 7
    with patch.dict(sys.modules,modules),patch.object(time,'sleep',lambda s:None),contextlib.redirect_stdout(io.StringIO()):
        try:
            if mode=='remove':
                ns=dict(time=time)
                tree=ast.parse(removal)
                keep=[node for node in tree.body if isinstance(node,(ast.ClassDef,ast.FunctionDef)) and
                      node.name in ('remove','scope','windows','visible_windows','blockers','Stop','label','one')]
                exec(compile(ast.Module(body=keep,type_ignores=[]),'staged','exec'),ns)
                row=Obj(index=0,state=False,target=True)
                selected=Obj(element_info=Obj(),iface_selection_item=Obj(Select=lambda:None))
                ns.update(CENTER=output,BASELINE={7:(7,)},row_parts=lambda *a:(editor,selected),
                          current=lambda *a:(row,None),selection_is_only=lambda *a:True)
                ns['remove'](Obj(tab=tab,read=lambda i:(row,None)),None,row,output)
            else:
                job=H/f'install_next/outclear/output_{mode}.py'
                exec(compile(job.read_text(),str(job),'exec'),{})
        except (RuntimeError,ValueError):
            assert fault,(mode,fault)
        else:
            assert not fault,(mode,fault)
    assert calls.count('invoke')==(1 if mode!='read' and fault in ('','dialog','uncertain') else 0),calls
    if fault in ('dialog','uncertain','modal','during_read'): assert changed in ws

with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as directory:
    d=Path(directory)
    shutil.copytree(H,d/'tools',ignore=shutil.ignore_patterns('*.before*','cal_evidence'))
    shutil.copytree(ROOT/'v37',d/'v37')
    receipt=d/'predecessor'
    receipt.write_text(f'FastPass50K v33 {DAY} {R2} {A11} {pin(PREV)} {G}\n')
    inst=d/'tools/install_next'
    run(['bash',inst/'stage.sh',EVENING,BUILD,receipt])
    for path in (inst/EVENING/'old_remove.py',H/'fp_5_remove_old_remove.py'):
        source=path.read_text()
        assert not any(k in source for k in ('click_input','send_keys','mouse.'))
        for fault in ('','modal','foreground','foreign','uncertain','dialog'):
            ui('remove',fault,source)
for fault in ('','modal','foreground','foreign','uncertain','dialog','during_read'):
    ui('clear',fault)
ui('read','')
ui('read','during_read')
print('F8 staged legacy and A13 Remove plus Output jobs, foreground/owner/modal and uncertain single invocation PASS')
