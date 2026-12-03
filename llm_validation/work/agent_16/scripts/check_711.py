t=(['a'],)
try: t[0]+=['d']
except TypeError as e: print("TypeError:",e)
print(t)
t[0].append('c'); print(t)
e=t[0]; e+=['e']; print(t)
