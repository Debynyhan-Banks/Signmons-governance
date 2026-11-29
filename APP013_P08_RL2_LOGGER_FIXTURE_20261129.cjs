// Inert actual application-filter/logger serialization; fictional exceptions only.
const fs=require('node:fs');const path=require('node:path');const B='/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery';
require(path.join(B,'node_modules/ts-node/register/transpile-only'));
const {UnauthorizedException,ConsoleLogger}=require(path.join(B,'node_modules/@nestjs/common'));
const {SanitizedExceptionFilter}=require(path.join(B,'src/common/filters/sanitized-exception.filter.ts'));
const {LoggingService}=require(path.join(B,'src/logging/logging.service.ts'));
const scope=JSON.parse(fs.readFileSync(process.argv[2]||'/private/tmp/rl2-scope.json','utf8'));
const rows=[];const savedOut=process.stdout.write,savedErr=process.stderr.write;
for(const colors of [false,true])for(const message of [...Object.keys(scope.messageCategories),'PRIVATE_SENTINEL']){
 const logger=new LoggingService();logger.logger=new ConsoleLogger('CallDeskLogger',{colors});let output='',errorBytes=0,response;
 const host={switchToHttp:()=>({getRequest:()=>({method:'GET',url:scope.routeSuffix}),getResponse:()=>({status:status=>({json:body=>{response={status,body}}})})})};
 try{process.stdout.write=s=>{output+=s;return true};process.stderr.write=s=>{errorBytes+=Buffer.byteLength(s);return true};new SanitizedExceptionFilter(logger).catch(new UnauthorizedException(message),host)}finally{process.stdout.write=savedOut;process.stderr.write=savedErr}
 if(!output.includes(scope.marker)||response.status!==401||response.body.message.includes('PRIVATE_SENTINEL')||!errorBytes)throw Error('FIXTURE_BOUNDARY');
 rows.push({colors,expected:scope.messageCategories[message]??'UNCLASSIFIED_WARNING',output});
}
fs.writeFileSync(process.argv[3]||'/private/tmp/rl2-logger-fixture.json',JSON.stringify({fictional:true,rows},null,2)+'\n');console.log(JSON.stringify({actualFilterAndLoggerCases:rows.length,providerCalls:0}));
