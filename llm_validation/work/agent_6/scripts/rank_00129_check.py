import numpy as np
A=np.ones((5,12),int); B=np.arange(5)
def t(f):
    try: return f().shape
    except Exception as e: return type(e).__name__+": "+str(e)[:70]
print("concat raw", t(lambda: np.concatenate((A,B),axis=1)))
print("vstack raw", t(lambda: np.vstack((A,B))))
print("newaxis", t(lambda: np.concatenate((A,B[:,np.newaxis]),axis=1)))
print("None", t(lambda: np.concatenate((A,B[:,None]),axis=1)))
print("column_stack", t(lambda: np.column_stack((A,B))))
print("hstack raw", t(lambda: np.hstack((A,B))))
print("atleast_2d shape", np.atleast_2d(B).shape)
print("concat atleast_2d", t(lambda: np.concatenate((A,np.atleast_2d(B)),axis=1)))
print("expand_dims", np.expand_dims(B,1).shape)
