import sys, json, numpy as np
D=json.load(open(sys.argv[1])); A,B=D['A'],D['B']; N=A*B; S=int(sys.argv[3])
M=np.zeros((N,N)); rhs=np.zeros((N,2))
for u,v,dx,dy,w,ax,ay in D['edges']:
    M[u,u]+=1; M[u,v]-=1; rhs[u]+=np.array([dx*A,dy*B],float)
M[0,:]=0; M[0,0]=1; rhs[0]=0
X=np.linalg.solve(M,rhs)
D['scale']=S; D['pos']={u:[int(round(X[u,0]*S)),int(round(X[u,1]*S))] for u in range(N)}
json.dump(D,open(sys.argv[2],'w'))
