import subprocess, time, sys

start = time.time()
start_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(start))
print("START:", start_str, flush=True)

proc = subprocess.run(
    [sys.executable, "preprocessing/preprocess_expanded.py"],
    capture_output=True,
    text=True,
    cwd=r"C:\Users\ishaan mhalgi\Desktop\coding\eths",
)

end = time.time()
elapsed = end - start

print(proc.stdout)
if proc.stderr:
    print("=== STDERR (tail) ===")
    print(proc.stderr[-2000:])
print("=== TIMING ===")
print("Elapsed: %.1f seconds (%.2f minutes)" % (elapsed, elapsed/60))
print("Exit code:", proc.returncode)
print("END:", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(end)))
