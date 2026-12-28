"""Prints Trivy reports for the namespace nbd-play: what Image security shows in the comparison."""
import json,datetime as D
now=D.datetime.now(D.timezone.utc)
ts=lambda days:(now-D.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
NG="sha256:6784fb0834aa7dbbe12e3d7471e69c290df3e6ba810dc38b34ae33d3c1c05f7d"; BB="sha256:73aaf090f3d85aa34ee199857f03fa3a95c8ede2ffd4cc2cdb5b94e566b11662"
NS="nbd-play"; out=[]
def v(i,p,was,sev,fix): return {"vulnerabilityID":i,"resource":p,"installedVersion":was,"fixedVersion":fix,"severity":sev,"title":p+" issue","primaryLink":"https://avd.aquasec.com/nvd/"+i.lower(),"links":[],"target":"","publishedDate":ts(60),"lastModifiedDate":ts(30)}
def rep(name,kind,wl,repo,tag,digest,vs,days):
    c=lambda s:sum(x["severity"]==s for x in vs)
    out.append({"apiVersion":"aquasecurity.github.io/v1alpha1","kind":"VulnerabilityReport","metadata":{"name":name,"namespace":NS,"labels":{"trivy-operator.resource.kind":kind,"trivy-operator.resource.name":wl,"trivy-operator.resource.namespace":NS,"trivy-operator.container.name":"main"}},
     "report":{"scanner":{"name":"Trivy","vendor":"Aqua Security","version":"0.69.3"},"registry":{"server":"index.docker.io"},"artifact":{"repository":repo,"tag":tag,"digest":digest},"os":{"family":"debian","name":"12"},"updateTimestamp":ts(days),"summary":{"criticalCount":c("CRITICAL"),"highCount":c("HIGH"),"mediumCount":c("MEDIUM"),"lowCount":c("LOW"),"unknownCount":0,"noneCount":0},"vulnerabilities":vs}})
ng=[v("CVE-2026-1001","openssl","3.0.11-1","CRITICAL","3.0.15-1"),v("CVE-2026-1002","openssl","3.0.11-1","CRITICAL","3.0.14-1"),v("CVE-2026-1003","openssl","3.0.11-1","HIGH","3.0.15-1"),v("CVE-2026-1004","openssl","3.0.11-1","HIGH","3.0.15-1"),v("CVE-2026-1005","curl","7.88.1-10","HIGH","7.88.1-10+deb12u8"),v("CVE-2026-1006","curl","7.88.1-10","HIGH","7.88.1-10+deb12u8"),v("CVE-2026-1007","libc6","2.36-9","HIGH","")]+[v(f"CVE-2026-11{i:02}","zlib1g","1.2.13","MEDIUM","") for i in range(3)]
rep("replicaset-web-5f6b7c-nginx","ReplicaSet","web-5f6b7c","library/nginx","1.27",NG,ng,2)
rep("statefulset-cache-redis","StatefulSet","cache","library/redis","7.2","sha256:"+"2"*64,[v("CVE-2026-2001","libssl","3.1","HIGH",""),v("CVE-2026-2002","libssl","3.1","HIGH",""),v("CVE-2026-2003","tar","1","LOW","")],2)
rep("statefulset-db-postgres","StatefulSet","db","library/postgres","15","sha256:"+"5"*64,[v("CVE-2026-5001","gosu","1.14","CRITICAL","1.17")],10)
rep("replicaset-app-6d5f-app","ReplicaSet","app-6d5f","team-a/app","2.1","sha256:"+"4"*64,[v(f"CVE-2026-40{i:02}","perl","5.36","MEDIUM" if i<4 else "LOW","5.38" if i==0 else "") for i in range(6)],2)
def ck(i,sev,t,r,ok=False,c="nginx"): return {"checkID":i,"title":t,"severity":sev,"category":"Kubernetes Security Check","description":t+": the operator's description.","remediation":r,"messages":[f"Container '{c}' of Deployment 'web' should change this"],"scope":{"type":"Container","value":c},"success":ok}
def conf(name,kind,wl,cs,days):
    c=lambda s:sum(x["severity"]==s and not x["success"] for x in cs)
    out.append({"apiVersion":"aquasecurity.github.io/v1alpha1","kind":"ConfigAuditReport","metadata":{"name":name,"namespace":NS,"labels":{"trivy-operator.resource.kind":kind,"trivy-operator.resource.name":wl,"trivy-operator.resource.namespace":NS}},"report":{"scanner":{"name":"Trivy","vendor":"Aqua Security","version":"0.69.3"},"updateTimestamp":ts(days),"summary":{"criticalCount":c("CRITICAL"),"highCount":c("HIGH"),"mediumCount":c("MEDIUM"),"lowCount":c("LOW")},"checks":cs}})
web=[ck("KSV017","CRITICAL","Privileged container","Change 'containers[].securityContext.privileged' to 'false'."),ck("KSV014","HIGH","Root file system is not read-only","Change 'containers[].securityContext.readOnlyRootFilesystem' to 'true'."),ck("KSV118","HIGH","Default security context configured","Set a security context for the pod and its containers."),ck("KSV001","MEDIUM","Can elevate its own privileges","Set 'containers[].securityContext.allowPrivilegeEscalation' to 'false'."),ck("KSV011","LOW","CPU not limited","Set a limit value under 'containers[].resources.limits.cpu'."),ck("KSV016","LOW","Memory requests not specified","Set 'containers[].resources.requests.memory'.")]+[ck(f"KSV9{i:02}","LOW","ok","",True) for i in range(18)]
conf("replicaset-web-5f6b7c","ReplicaSet","web-5f6b7c",web,1)
conf("statefulset-cache","StatefulSet","cache",[web[1],web[4],web[5]],1)
conf("replicaset-logger-846dd6b449","ReplicaSet","logger-846dd6b449",[web[3],web[4]],1)
conf("service-web","Service","web",[],1)
conf("replicaset-app-6d5f","ReplicaSet","app-6d5f",[web[4]],10)
print(json.dumps({"apiVersion":"v1","kind":"List","items":out}))
