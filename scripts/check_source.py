import compileall

if __name__=="__main__":
    passed=compileall.compile_dir(".",quiet=1,force=True,maxlevels=12)
    print("Python syntax check:", "PASS" if passed else "FAIL")
    raise SystemExit(0 if passed else 1)
