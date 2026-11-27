import AVFoundation
import AudioToolbox
// Isolamento de voz da Apple (AUSoundIsolation), offline. Uso: iso entrada.wav saida.wav
let a=CommandLine.arguments
let inURL=URL(fileURLWithPath:a[1]), outURL=URL(fileURLWithPath:a[2])
let file=try AVAudioFile(forReading:inURL); let fmt=file.processingFormat
let engine=AVAudioEngine(); let player=AVAudioPlayerNode()
let desc=AudioComponentDescription(componentType:kAudioUnitType_Effect,componentSubType:0x766f6973,componentManufacturer:kAudioUnitManufacturer_Apple,componentFlags:0,componentFlagsMask:0)
let fx=AVAudioUnitEffect(audioComponentDescription:desc)
engine.attach(player); engine.attach(fx)
engine.connect(player,to:fx,format:fmt); engine.connect(fx,to:engine.mainMixerNode,format:fmt)
AudioUnitSetParameter(fx.audioUnit,95782,kAudioUnitScope_Global,0,100,0)
try engine.enableManualRenderingMode(.offline,format:fmt,maximumFrameCount:4096)
try engine.start(); player.scheduleFile(file,at:nil); player.play()
let out=try AVAudioFile(forWriting:outURL,settings:[AVFormatIDKey:kAudioFormatLinearPCM,AVSampleRateKey:fmt.sampleRate,AVNumberOfChannelsKey:fmt.channelCount,AVLinearPCMBitDepthKey:16,AVLinearPCMIsFloatKey:false])
let buf=AVAudioPCMBuffer(pcmFormat:engine.manualRenderingFormat,frameCapacity:4096)!
let total=file.length+AVAudioFramePosition(fmt.sampleRate*0.5)
while engine.manualRenderingSampleTime<total {
  let n=min(4096,AVAudioFrameCount(total-engine.manualRenderingSampleTime))
  let st=try engine.renderOffline(n,to:buf)
  if st == .success { try out.write(from:buf) } else if st == .error { break }
}
player.stop(); engine.stop(); print("ok")
