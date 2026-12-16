from common import *
import textwrap
file=Path(sys.argv[1])
if file.suffix=='.json':
    q,=json.loads((Path(os.environ['MOCK'])/'queue').read_text())
    example=(ROOT/'tests_i111/test_install.py').read_text()
    exec(textwrap.dedent(example[example.index('        sa={'):example.index('        (I/"meta")')]))
    meta.update(started='2026-12-15 16:01:10',finished='2026-12-15 16:02:00')
    if os.environ['FAULT']=='badmeta':meta['finished']='2026-12-15 16:03:01'
    file.write_text(json.dumps(meta))
else:
    file.write_text('synthetic download\n')
