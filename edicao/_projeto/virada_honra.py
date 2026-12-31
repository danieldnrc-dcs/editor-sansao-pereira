# Mensagem de 31/12 no Templo de Salomao (Virada da Honra): selfie corrida, sem os 8,7 s iniciais sem fala; legendas no alto, acima da cabeca e da placa
import json
S='/tmp/claude-0/s/952569266837/scratchpad'; CY=330; A0=8.75; A1=109.1
C=[(8.85,10.4,"olá!","Deus ilumine e abençoe"),(10.4,13.6,"você que está acompanhando","esse vídeo"),(13.6,16.8,"e toda a sua família,","seus amigos"),(16.8,19.05,"aqueles que são","do seu relacionamento"),
 (19.1,21.3,"hoje é dia","31 de dezembro"),(21.3,23.3,"último dia","do ano de 2026"),(23.3,25.8,"daqui a pouquinho,","2027"),(25.8,28.4,"eu estou aqui no momento no","Templo de Salomão"),
 (28.4,30.0,"tudo preparado,","tudo pronto"),(30.0,31.3,"essa reunião","se dará início"),(31.3,33.85,"às 9 horas da noite,","às 21 horas"),(33.85,35.1,"tanto no","Templo de Salomão"),
 (35.1,37.4,"como também na Igreja Universal","do Reino de Deus"),(37.4,39.0,"","mais próxima de você"),(39.0,41.6,"eu estarei em","Parque Paulistano"),(41.6,44.05,"nessa noite, a partir das","21 horas"),
 (44.05,46.6,"vamos entrar o ano","na presença de Deus"),(46.6,49.3,"olha, Deus está preparando","coisas maravilhosas"),(49.3,51.4,"para você,","para toda a sua família"),(51.4,53.5,"porque esse ano é","o ano do jubileu"),
 (53.5,55.1,"","não peça nada"),(55.1,56.6,"porque Ele sabe","das suas necessidades"),(56.6,58.9,"das suas lutas,","das suas dificuldades"),(58.9,61.2,"dos seus problemas,","e Ele vai corresponder"),
 (61.2,63.7,"Ele vai dar muito mais","do que você precisa"),(63.7,65.3,"se você","buscá-Lo"),(65.3,67.0,"se você se","voltar para Ele"),(67.0,68.5,"se você ouvir","a palavra dEle"),
 (68.6,70.0,"ah, eu quero","agradecer você"),(70.0,73.05,"que nos acompanhou","nesse ano de 2026"),(73.05,74.6,"que tem acompanhado","o nosso trabalho"),(74.6,76.7,"tem se empenhado,","tem divulgado"),
 (76.7,77.9,"","muito obrigado"),(77.9,80.9,"inclusive, se não conseguimos","atender em alguma demanda"),(80.9,83.5,"desculpe, mas estamos aqui","à sua inteira disposição"),(83.5,85.7,"pode continuar","contatando conosco"),
 (85.7,88.5,"envie mensagens","aqui pelo Instagram"),(88.5,89.8,"pelo","nosso grupo"),(89.8,91.0,"através da","assessoria"),(91.0,92.7,"o que você precisar,","tiver no nosso alcance"),
 (92.7,95.6,"nos consulte, porque com certeza","iremos atender"),(95.7,98.0,"ora, esse ano","que se inicia"),(98.0,100.5,"vai ser um ano de","diagnósticos negativos"),(100.5,101.8,"","infelizmente"),
 (101.8,102.9,"olha só","quanto calor!"),(102.9,105.0,"mas com Deus","a gente vai vencer tudo"),(105.0,107.2,"forte abraço deste amigo","Sansão Pereira"),(107.2,109.0,"e até","2027!")]
TT=[{"from":a,"to":b,"cy":CY,"step":0.1,"lines":([["s",s]] if s else [])+[["g",g]]} for a,b,s,g in C]
TT.append({"from":A0,"to":A0+3.0,"cy":1500,"ready":True,"dark":True,"lines":[["m","hoje · 31 de dezembro · 21h"],["o","Virada"],["o","da Honra"]]})
json.dump({"name":"viradahonra","main":S+"/n2/novo2_g.mov","fps":"24/1","segs":[[A0,A1]],"sharpen":0.3,"titles":TT,"audio":{"lufs":-15}},open('projeto_viradahonra.json','w'),ensure_ascii=False,indent=1)
