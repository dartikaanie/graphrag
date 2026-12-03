import subprocess
# env change persists within one shell invocation, not across separate calls (stdlib only, harmless commands)
r1 = subprocess.run("export FOO=bar", shell=True)
r2 = subprocess.run("echo [${FOO}]", shell=True, capture_output=True, text=True)
r3 = subprocess.run("export FOO=bar\necho [${FOO}]", shell=True, capture_output=True, text=True)
print(r2.stdout.strip(), r3.stdout.strip())
