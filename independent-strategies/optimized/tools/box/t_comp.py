# timeout=30
import py_compile
for f in (r'C:\ats\runner_new.py', r'C:\ats\sa_new.py'):
    py_compile.compile(f, doraise=True)
print('compile fine')
