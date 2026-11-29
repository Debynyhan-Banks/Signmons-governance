// Actual Nest lifecycle methods with an inert adapter: no socket/app/provider startup.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');const {EventEmitter}=require('node:events');
const B='/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery';
require(path.join(B,'node_modules/ts-node/register/transpile-only'));
const {Logger}=require(path.join(B,'node_modules/@nestjs/common'));
const {NestFactory}=require(path.join(B,'node_modules/@nestjs/core/nest-factory.js'));
const {NestApplication}=require(path.join(B,'node_modules/@nestjs/core/nest-application.js'));
const {NestApplicationContext}=require(path.join(B,'node_modules/@nestjs/core/nest-application-context.js'));
const {LoggingService}=require(path.join(B,'src/logging/logging.service.ts'));
let socketCalls=0;const net=require('node:net'),originalListen=net.Server.prototype.listen;
net.Server.prototype.listen=function(){socketCalls++;throw Error('NO_SOCKET_ALLOWED')};
(async()=>{
 const cases=[];const originalOut=process.stdout.write,originalErr=process.stderr.write;
 try{
  for(const [name,options,flushExpected] of [['default',{bufferLogs:true,rawBody:true},true],['explicit_true',{bufferLogs:true,autoFlushLogs:true},true],['explicit_false_control',{bufferLogs:true,autoFlushLogs:false},false]]){
   let out='',err='',adapterCalls=0;process.stdout.write=s=>{out+=s;return true};process.stderr.write=s=>{err+=s;return true};
   try{
    NestFactory.registerLoggerConfiguration(options);const logging=new LoggingService();logging.warn('FICTIONAL_BEFORE_LISTEN','LifecycleWitness');assert.equal(out,'');assert.equal(Logger.isBufferAttached,true);
    const server=new EventEmitter();server.address=()=>({address:'INERT_NO_SOCKET',port:0});const host={listening:false};
    const fake={assertNotInPreviewMode:()=>{},isInitialized:true,appOptions:options,container:{getHttpAdapterHostRef:()=>host},httpServer:server,httpAdapter:{listen:(_,...args)=>{adapterCalls++;args.at(-1)()}},flushLogs:NestApplicationContext.prototype.flushLogs,logger:{error:()=>{throw Error('UNEXPECTED_ADAPTER_ERROR')}}};
    await NestApplication.prototype.listen.call(fake,0);assert.equal(adapterCalls,1);assert.equal(host.listening,true);assert.equal(Logger.isBufferAttached,!flushExpected);assert.equal(out.includes('FICTIONAL_BEFORE_LISTEN'),flushExpected);
    logging.warn('FICTIONAL_AFTER_LISTEN','LifecycleWitness');assert.equal(out.includes('FICTIONAL_AFTER_LISTEN'),flushExpected);assert.equal(err,'');
    const result={name,bufferedBefore:true,defaultListenFlushObserved:flushExpected,bufferAttachedAfterListen:Logger.isBufferAttached,subsequentWarningImmediate:out.includes('FICTIONAL_AFTER_LISTEN'),adapterCallbacks:adapterCalls};
    Logger.flush();assert.equal(Logger.isBufferAttached,false);assert.equal(Logger.logBuffer.length,0);result.localBufferCleanup=true;cases.push(result);
   }finally{Logger.flush();process.stdout.write=originalOut;process.stderr.write=originalErr}
  }
 }finally{net.Server.prototype.listen=originalListen;process.stdout.write=originalOut;process.stderr.write=originalErr}
 assert.equal(socketCalls,0);const result={status:'PASS',cases,socketCalls,providerCalls:0,applicationConstructed:false,realSqlCalls:0,credentialReads:0};fs.writeFileSync(process.argv[2]||'/private/tmp/rl2-logger-lifecycle.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
})().catch(()=>{console.error('LOCAL_LIFECYCLE_WITNESS_FAILED');process.exitCode=1});
