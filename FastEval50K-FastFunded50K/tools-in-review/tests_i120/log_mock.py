"""Execute the actual embedded reader with synthetic daily files and a bounded test clock."""
from common import *
import datetime as dt
source=Path(sys.argv[1]).read_text()
d=Path(os.environ['MOCK'])
args=re.search(r"python.exe -I - \$dir '([^']+)'",source)[1]
sys.argv=['-',str(d),args]
fault=os.environ['FAULT']
class Date(dt.date):
    @classmethod
    def today(cls):return cls(2026,12,15)
class Clock(dt.datetime):
    @classmethod
    def now(cls):return cls(2026,12,15,16,3,0)
dt.date,dt.datetime=Date,Clock
time.monotonic=iter([0,26]).__next__
p=d/'log.20261215.00001.txt'
def row(t,msg='note'):return f'2026-12-15 16:{t}:000|1|0|{msg}\n'
if args.endswith('before'):
    p.write_text(row('01:01' if fault=='no-start' else '00:50'))
else:
    content=row('01:30')+row('02:36')
    if fault=='silent':content=row('02:36')
    if fault=='stale':content=''
    if fault=='no-end':content=row('01:30')
    if fault=='out-of-run':content=row('01:04')+row('02:36')
    if fault=='error':content=row('01:30','FastEval50K ERROR')+row('02:36')
    if fault=='boundary':content='unparsed\n'+content
    if fault=='reversed':content=row('01:35')+content
    if fault=='truncated':p.write_text(row('00:51'))
    if fault=='rotation':p.rename(d/'log.20261215.00002.txt')
    if fault=='extra':
        print('log acquired: True\nrelevant error lines: 0\nunparsed lines in the window: 0\nuntimed lines at the window boundary: 0')
        sys.exit()
    with p.open('a') as out:out.write(content)
exec(compile(source.split("@'\n",1)[1].split("\n'@",1)[0],'generated ntlog check','exec'),{})
