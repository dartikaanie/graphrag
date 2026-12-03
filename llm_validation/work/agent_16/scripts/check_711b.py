t=(['a'],)
try: t[0]+=['d']
except Exception as e: print(type(e).__name__, e)
print(t)  # list changed despite error
