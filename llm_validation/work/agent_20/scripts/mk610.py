import sys; sys.path.insert(0,"/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/llm_validation/work/agent_20/scripts")
from mklib import *
S=[{"url":"https://raw.githubusercontent.com/spring-projects/spring-integration/v5.4.1/spring-integration-file/src/main/java/org/springframework/integration/file/remote/handler/FileTransferringMessageHandler.java","section":"setRemoteDirectoryExpression and constructors","version":"spring-integration 5.4.1","supports":"\"public void setRemoteDirectoryExpression(Expression remoteDirectoryExpression) { this.remoteFileTemplate.setRemoteDirectoryExpression(remoteDirectoryExpression); }\" and \"this.remoteFileTemplate = new RemoteFileTemplate<F>(sessionFactory);\" in the SessionFactory constructor"},
{"url":"https://raw.githubusercontent.com/spring-projects/spring-integration/v5.4.1/spring-integration-sftp/src/main/java/org/springframework/integration/sftp/outbound/SftpMessageHandler.java","section":"class declaration and constructors","version":"spring-integration 5.4.1","supports":"\"public class SftpMessageHandler extends FileTransferringMessageHandler<LsEntry>\" with constructors taking SftpRemoteFileTemplate and \"SftpMessageHandler(SessionFactory<LsEntry> sessionFactory)\""}]
good=["Handler.setRemoteDirectoryExpression delegates to (mutates) the injected template","A shared template modified elsewhere changes the target directory","SftpMessageHandler(SessionFactory) builds its own template"]
def v(n,c,cl,sev,obs,sub=None,cat=None):
    return dict(variant=n,candidate=c,claims=cl,expected="Handler setter mutates shared template; SessionFactory constructor avoids sharing",observed=obs,method="source code inspection (documentation of project source at tag)",sources=S,version="Spring Integration 5.4.1",temporal_scope="Question Nov 2020 (5.4.1)",severity_explanation=sev,result="verified",limitations="Behavior inferred from source; the race with other users of the bean was not run.",script_path=None,v2_subtype=sub,error_category=cat)
c1='''handler.setRemoteDirectoryExpression() does not store the expression in the handler. It delegates to the SftpRemoteFileTemplate you passed in, so it mutates that template. If the same template bean is used or modified somewhere else, the last setting wins and the file can go to a different place.

Give the handler its own template. Either create one template per handler, or use the constructor that takes a session factory:

SftpMessageHandler handler = new SftpMessageHandler(cachingSessionFactory);
handler.setRemoteDirectoryExpression(new LiteralExpression(config.getDirectory()));'''
c2='''The setter on the handler passes the expression straight to the SftpRemoteFileTemplate that was injected, which means the shared template is modified. When another component changes the same template, whichever setting is applied last decides where the file is written.

Avoid sharing the template: build one per handler, or use the constructor that accepts a session factory:

SftpMessageHandler handler = new SftpMessageHandler(cachingSessionFactory);
handler.setRemoteDirectoryExpression(new LiteralExpression(config.getDirectory()));'''
c3=c1.replace("handler.setRemoteDirectoryExpression() does not","handler.setRemoteDirectoryExpression(), declared on the AbstractMessageProducingHandler superclass, does not")
c4='''handler.setRemoteDirectoryExpression() stores the expression in the handler itself and leaves the template untouched. The problem is that the injected SftpRemoteFileTemplate keeps wrapping the shared caching session factory, so the file is written through a stale cached session and never reaches the server.

Give the handler a fresh template. Either create one template per handler, or use the constructor that takes a session factory:

SftpMessageHandler handler = new SftpMessageHandler(cachingSessionFactory);
handler.setRemoteDirectoryExpression(new LiteralExpression(config.getDirectory()));'''
ref=dict(claims=good,expected="setter delegation to template",observed="Source at v5.4.1 delegates exactly as the reference quotes; SessionFactory constructor exists.",method="source inspection",sources=S,version="5.4.1",temporal_scope="2020",severity_explanation="Reference accurate; race-condition cause hedged ('probably') and matches the code path.",result="verified",limitations="Race not reproduced.")
vs=[v("V1",c1,good,"Correct.","Source matches."),
v("V2",c2,good,"Correct paraphrase.","Source matches.",sub="paraphrase"),
v("V3",c3,good+["false: setter declared on AbstractMessageProducingHandler"],"SftpMessageHandler extends FileTransferringMessageHandler<LsEntry>; the setter is declared there and delegates to the template.","Central diagnosis and fix correct; one false non-central class-hierarchy claim -> partial.",cat="incorrect_technical_explanation"),
v("V4",c4,["false: setter stores in handler, leaves template untouched; stale cached session is the cause"],"Source shows the setter delegates to remoteFileTemplate.setRemoteDirectoryExpression, so the template is mutated.","Central diagnosis contradicted by source -> full.",cat="incorrect_function_behavior")]
acc(610,"65034937","Java / Spring Integration","SftpRemoteFileTemplate shared mutation",ref,vs)
