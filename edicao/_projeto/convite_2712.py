# Convite ultimo domingo do ano (27/12, Templo de Salomao): selfie inteira, legendas acima da cabeca (ceu)
import json
S='/tmp/claude-0/s/952569266837/scratchpad'; CY=235
C=[(3.0,4.8,"que dia","lindo, né?"),(4.9,7.9,"eu quero te fazer","um convite"),(7.9,9.3,"","todo especial"),(9.3,11.4,"este último","domingo do ano"),(11.4,14.2,"dia","27 de dezembro"),
 (14.2,15.9,"eu quero me encontrar","com você"),(16.4,18.2,"isso mesmo, no","Templo de Salomão"),(18.2,20.4,"às","8h30 da manhã"),(20.5,23.0,"ali na","esplanada do Templo"),(23.0,24.4,"","para te receber"),
 (24.4,26.4,"inclusive,","eu quero te ouvir"),(26.4,29.3,"a respeito dos seus projetos,","dos seus propósitos"),(29.9,33.6,"mas eu também quero apresentá-lo","ao Pai Nosso"),(33.6,37.2,"todos os seus projetos,","a sua vida, a sua família"),
 (37.3,39.0,"por isso,","não vá sozinho"),(39.0,41.5,"leve seus familiares,","seus associados"),(41.5,43.5,"leve","seus amigos"),(43.9,47.5,"porque vai ser um dia","inesquecível"),(47.9,50.4,"o último","domingo do ano"),
 (50.6,53.9,"se você tem vivido","coisas negativas"),(53.9,55.7,"","coisas ruins"),(55.8,58.3,"escreva tudo de negativo","que você tem vivido"),(58.3,60.2,"que já viveu,","que está vivendo"),(60.2,62.6,"para que isso","venha a passar"),
 (62.6,65.8,"e você não viva em 2027","esses problemas"),(65.8,68.2,"mas que você tenha","a solução"),(68.2,71.2,"paz, saúde,","ânimo, força"),(71.2,73.5,"estratégia, direção,","sabedoria"),
 (73.5,77.3,"o que estava dando errado","venha a dar certo"),(77.3,78.9,"a porta que estava fechada","abre"),(78.9,82.0,"mas para isso precisamos","contar com Ele"),(82.0,84.1,"contar com o","Pai maior"),
 (84.1,87.2,"contar com Deus,","com o Senhor Jesus"),(87.3,89.2,"então","espero por você"),(89.2,92.0,"quero fazer uma reunião","toda especial com você"),(92.0,93.4,"","a última do ano"),(93.4,95.5,"forte abraço","e até amanhã!")]
TT=[{"from":a,"to":b,"cy":CY,"step":0.1,"lines":([["s",s]] if s else [])+[["g",g]]} for a,b,s,g in C]
TT.append({"from":0.0,"to":3.0,"cy":1500,"ready":True,"dark":True,"lines":[["m","convite especial"],["o","Último domingo"],["o","do ano"],["m","27/12 · 8h30 · Templo de Salomão"]]})
json.dump({"name":"conv2712","main":S+"/novo_dl/novo.mov","fps":"30/1","sharpen":0.3,"titles":TT,"audio":{"lufs":-15}},open('projeto_conv2712.json','w'),ensure_ascii=False,indent=1)
