"""Separate entry point for a reviewed isolated lab image. Never issues rehearsal receipts."""
import os
import re
import sys
from pathlib import Path
from cal_service import Service, H, BOX, JOB, MASK, BUILDS, digest, require, single, main

LAB = Path('/srv/fasteval-rehearsal')
CASES = ('bracket','timed','guard','transport','protection','delayed','dialog','recovery','restart')


class Lab(Service):
    def production_paths(self):
        require(H==LAB/'tools' and not any(p.exists() for p in (JOB,BOX,MASK)),
                'only on the isolated lab image with production paths absent')
        require(not any(k.startswith('CAL_') for k in os.environ),'lab overrides refused')
        self.root = LAB/'evidence'
        self.install = LAB/'install'/self.evening
        self.findings = LAB/'findings'
        self.job,self.guard,self.mask,self.box = (LAB/'transport'/p for p in
                                                 ('job.sh','guard.sh','mask.py','box_ps.sh'))
        for path in (self.job,self.guard,self.mask,self.box,self.findings,self.install,self.root):
            require(path.resolve(strict=True)==path,'redirected lab path')

    def approve(self,audit,stop,rev):
        require(not self.mock and not (self.install/'approved').exists()
                and not (self.install/'rehearsed').exists(),'lab requires its own authorization')
        case,nonce,baseline = single(self.install/'trial').split(' ')
        require(case in CASES and re.fullmatch('[0-9a-f]{32}',nonce) and
                re.fullmatch('[0-9a-f]{64}',baseline),'unknown trial or baseline')
        approved = ('ISOLATED-DEMO-ONLY '+case+' '+nonce+' '+baseline+' '+'/'.join(self.args)+
                    ' '+audit+' '+stop+' '+BUILDS[self.build]+' '+rev+' '+
                    ' '.join(digest(p) for p in (self.job,self.guard,self.mask,self.box)))
        require(single(self.install/'lab-authorized')==approved,'no independent trial authorization')
        return approved


if __name__=='__main__':
    if 'CAL_MOCK_DIR' in os.environ:
        sys.exit('Mock clock cannot rehearse')
    sys.exit(main(Lab))
