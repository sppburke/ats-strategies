"""Mock UIA only. Execute Analyzer and the grid popup portion of the generated form job."""
from common import *


def exercise(job,fault,trace):
    foreground=7
    ws=[]
    owners={}
    nt,gui=Obj(),Obj()
    sys.modules.update(ntui=nt,win32gui=gui,sa=Obj(),pywinauto=Obj(Desktop=object))
    sys.modules['comtypes.gen.UIAutomationClient']=Obj(IUIAutomationElement3=object)
    class Control:
        def __init__(self,k,title,role='Window',children=(),owner=0):
            owners[k]=owner
            self.handle=k
            self.title=title
            self.role=role
            self.parts=children
            self.element_info=Obj(runtime_id=(k,),class_name=role,control_type=role,name=title,automation_id='')
            self.iface_window=Obj(CurrentIsModal=False,Close=self.close)
            self.iface_invoke=Obj(Invoke=self.invoke)
            self.iface_expand_collapse=Obj(Expand=self.expand,Collapse=self.collapse)
        def process_id(self):return 10
        def window_text(self):return self.title
        def is_enabled(self):return not (fault=='disabled' and self.handle==20)
        def is_visible(self):return True
        def is_selected(self):return True
        def set_focus(self):focus(self.handle)
        def descendants(self,control_type=None):
            return [x for x in self.parts if not control_type or x.role==control_type]
        def close(self):
            trace('close '+str(self.handle))
            ws.remove(self)
            if fault=='after-close':ws.append(modal)
        def invoke(self):
            trace('invoke '+self.title)
            ws.remove(first)
            if fault=='uncertain':
                ws.append(modal)
                raise RuntimeError('uncertain invocation')
            if self.title=='New Strategy':
                ws.append(editor)
                focus(editor.handle)
            else: ws.append(analyzer(32))
        def expand(self):
            if self.title=='New':show()
            elif self.title=='Strategy':ws.append(menu)
            elif self.title=='FastEval':ws.append(child)
            else: raise AssertionError(self.title)
        def collapse(self):ws.remove(child if self.title=='FastEval' else menu)
    def focus(h):
        nonlocal foreground
        foreground=h
    def show():
        trace('show')
        ws.append(first)
        if fault=='foreign':owners[first.handle]=11
        if fault=='modal':ws.append(modal)
        if fault=='duplicate':ws.append(Control(54,'','Pane',owner=7))
        if fault=='foreground':focus(8)
        if fault=='grid':grid.iface_grid.CurrentRowCount=271
    def analyzer(n):
        marker=Control(60,'','ComboBox')
        marker.element_info.automation_id='StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType'
        marker.element_info.element=Obj(CurrentLabeledBy=None)
        return Control(n,'Strategy Analyzer',children=[marker,Control(61,'Strategy','ComboBox')])
    modal=Control(18,'Strategy Analyzer - Confirmation')
    modal.iface_window.CurrentIsModal=True
    editor=Control(90,'Strategies',owner=7)
    tab=Control(41,'Strategies','TabItem')
    tab.iface_selection_item=Obj(Select=lambda:None)
    grid=Control(42,'','DataGrid')
    grid.iface_grid=Obj(CurrentRowCount=270)
    grid.element_info.element=Obj(QueryInterface=lambda _:Obj(ShowContextMenu=show))
    center=Control(7,'Control Center',children=[tab,grid,Control(40,'New','MenuItem')])
    ws.append(center)
    nt.nt_windows=lambda pid:ws
    nt.nt_pid=lambda:10
    nt.control_center=lambda:center
    gui.GetForegroundWindow=lambda:foreground
    gui.GetWindow=lambda h,n:owners[h]
    gui.SetForegroundWindow=focus
    sa=job.name.startswith('sa_')
    item=Control(25,'Strategy Analyzer' if sa else 'New Strategy','MenuItem')
    first=Control(26,'','Menu',children=[item],owner=7)
    menu=Control(30,'','Menu',children=[Control(65,'FastEval','MenuItem')],owner=32)
    child=Control(31,'','Menu',children=[Control(66,'FastEval50K','MenuItem')],owner=32)
    if sa:
        ws.append(analyzer(20))
        if fault=='wrong-role':ws[-1].parts=[]
        if fault=='wrong-owner':owners[20]=15
        if fault=='wrong-title':ws[-1].title='Strategy Analyzer - Confirmation'
        if fault=='picker-owner':owners[30]=15
    if fault=='existing':ws.append(modal)
    if fault=='stale':
        ws.append(Control(19,'Other',children=[item]))
        first.parts=[]
    if fault=='ambiguous': first.parts=[item,item]
    if fault=='editor-owner':owners[90]=1
    text=job.read_text()
    if not sa:
        assert "DRILL_TIME = ''" in text and 'click_input' not in text
        text=text[:text.index('sb, = ')]
    exec(compile(text,str(job),'exec'),{})
    if not sa: print('missing: []\nmismatched: []\nCONFIGURED FORM 10 90')
