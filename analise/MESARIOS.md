# Mesários: o mesmo título registrado em mais de uma seção

Fonte: log de todas as urnas do país, nos dois turnos, cada turno lido do seu próprio pacote (`mesarios_nacional.py`). Antes da votação, cada urna registra os mesários pelo número do título. Se o título é de um eleitor da seção, a urna compara a digital com a do cadastro; se não é, guarda o número digitado e a digital lida na hora, sem conferir com cadastro nenhum. O número no log é o número declarado.

## Quantos

| turno   | logs lidos   | títulos de mesário distintos   | títulos em mais de uma seção   | seções envolvidas   | votos nessas seções   |
|:--------|:-------------|:-------------------------------|:-------------------------------|:--------------------|:----------------------|
| 1º      | 499.176      | 1.986.933                      | 7.171                          | 10.818              | 2.817.591             |
| 2º      | 499.178      | 1.988.377                      | 4.824                          | 6.121               | 1.626.351             |

Somando os dois turnos: 11.995 casos, 11.708 títulos diferentes (um mesmo título pode se repetir nos dois turnos), 4.443.942 votos nas seções envolvidas.

## Onde ficam as seções que compartilham o mesmo título

| onde                          | 1º turno   | 2º turno   | menor intervalo entre as seções, mediana (min)   |
|:------------------------------|:-----------|:-----------|:-------------------------------------------------|
| mesmo local de votação        | 6.741      | 4.424      | 279                                              |
| mesma zona, outro local       | 366        | 344        | 190                                              |
| mesmo município, outra zona   | 8          | 2          | 14                                               |
| outro município, mesmo estado | 20         | 16         | 5                                                |
| outro estado                  | 3          | 4          | 17                                               |
| envolve o exterior            | 33         | 34         |                                                  |

O intervalo é a menor diferença de horário (Brasília) entre uma ação do título numa seção e outra ação dele em outra seção, no mesmo dia. Casos com o exterior ficam sem intervalo (o relógio segue o fuso de cada país).

## Características

|          | títulos com dígitos verificadores válidos (%)   | eleitor em 2 ou mais das seções   | digital conferida com o cadastro em 2 ou mais   | eleitor de nenhuma das seções   |
|:---------|:------------------------------------------------|:----------------------------------|:------------------------------------------------|:--------------------------------|
| 1º turno | 97.6                                            | 12                                | 6                                               | 3.179                           |
| 2º turno | 97.2                                            | 9                                 | 4                                               | 2.622                           |

Para comparar: entre todos os títulos de mesário do país (repetidos ou não), 97.2% têm dígitos verificadores válidos. O restante são números digitados errado.

## A urna confere quem é o mesário?

Entre os mesários que eram eleitores da própria seção: quantos tiveram a digital conferida com o cadastro e quantos foram registrados depois de uma leitura que não conferiu (a urna anota a falha e segue).

|    | mesários eleitores da seção   | digital conferiu   | registrado sem conferir   | % sem conferir   |
|:---|:------------------------------|:-------------------|:--------------------------|:-----------------|
| 1º | 653.615                       | 531.258            | 104.695                   | 16.0             |
| 2º | 643.472                       | 526.666            | 99.529                    | 15.5             |

## Casos em municípios ou estados diferentes

Distância em linha reta entre os municípios; intervalo = menor diferença de horário (Brasília) entre ações do mesmo título nos dois lugares. "Eleitor em" = em quantas das seções o título é de eleitor da seção.

### Outro estado (7)

| turno   | código      | UF do título   | municipios                              | km     | menor intervalo   | velocidade necessária (km/h)   | eleitor em   | digital conferiu em   | título válido   |
|:--------|:------------|:---------------|:----------------------------------------|:-------|:------------------|:-------------------------------|:-------------|:----------------------|:----------------|
| 1       | m788f0b9eb4 | BA             | BA/Ribeira Do Pombal; RJ/Rio De Janeiro | 1443.0 | 2 min 42 s        | 32.067                         | 1            | 0                     | True            |
| 1       | mab5400494b | MG             | GO/Goianésia; MG/Ataléia                | 907.0  | 7 min 43 s        | 7.052                          | 0            | 0                     | False           |
| 1       | m7528fd6b86 | RS             | RJ/Petrópolis; SP/Mogi Mirim            | 392.0  | 16 min 56 s       | 1.389                          | 0            | 0                     | True            |
| 2       | mfff639c495 | SP             | BA/Barrocas; SP/Patrocínio Paulista     | 1343.0 | 27 min 53 s       | 2.890                          | 0            | 0                     | True            |
| 2       | m3e777c4028 | BA             | BA/Uibaí; GO/Anápolis                   | 916.0  | 54 min 0 s        | 1.018                          | 1            | 0                     | True            |
| 2       | maf12875809 | PR             | PR/Quatro Pontes; SP/São Paulo          | 743.0  | 0 min 47 s        | 56.911                         | 0            | 0                     | True            |
| 2       | me27f9ff77e | DF             | GO/Cidade Ocidental; TO/Palmas          | 662.0  | 48 min 28 s       | 820                            | 0            | 0                     | True            |

### Outro município, mesmo estado (36)

| turno   | código      | UF do título   | municipios                              | km    | menor intervalo   | velocidade necessária (km/h)   | eleitor em   | digital conferiu em   | título válido   |
|:--------|:------------|:---------------|:----------------------------------------|:------|:------------------|:-------------------------------|:-------------|:----------------------|:----------------|
| 1       | m9c72cef98f | PA             | PA/Bragança; PA/Rio Maria               | 784.0 | 0 min 3 s         | 940.800                        | 0            | 0                     | True            |
| 1       | mf5568509b8 | SP             | SP/Birigui; SP/Mauá                     | 482.0 | 9 min 8 s         | 3.166                          | 0            | 0                     | True            |
| 1       | m5bfb61158e | SP             | SP/Diadema; SP/Guaraci                  | 445.0 | 6 min 45 s        | 3.956                          | 0            | 0                     | True            |
| 1       | m360e51f74a | PE             | PE/São Lourenço Da Mata; PE/Tabira      | 269.0 | 0 min 44 s        | 22.009                         | 0            | 0                     | True            |
| 1       | mfb6719112f | RS             | RS/Rosário Do Sul; RS/Santa Maria       | 152.0 | 21 min 34 s       | 423                            | 0            | 0                     | True            |
| 1       | m485f43f37a | SP             | SP/Limeira; SP/São Paulo                | 138.0 | 0 min 19 s        | 26.147                         | 0            | 0                     | True            |
| 1       | m9ae742b8d8 | SP             | SP/São Miguel Arcanjo; SP/São Paulo     | 135.0 | 18 min 46 s       | 432                            | 0            | 0                     | True            |
| 1       | m556e9902bf | PE             | PE/Caruaru; PE/Jaboatão Dos Guararapes  | 115.0 | 19 min 56 s       | 346                            | 0            | 0                     | True            |
| 1       | m39ef28aefb | MG             | RJ/Angra Dos Reis; RJ/Rio De Janeiro    | 104.0 | 0 min 21 s        | 17.829                         | 0            | 0                     | True            |
| 1       | ma026875928 | SP             | SP/Atibaia; SP/São Bernardo Do Campo    | 75.0  | 0 min 54 s        | 5.000                          | 1            | 0                     | True            |
| 1       | m73fec6c92b | CE             | CE/Maracanaú; CE/Ocara                  | 70.0  | 41 min 21 s       | 102                            | 1            | 1                     | True            |
| 1       | mf2be9d76e2 | TO             | TO/Palmas; TO/Porto Nacional            | 63.0  | 3 min 27 s        | 1.096                          | 1            | 1                     | True            |
| 1       | mcdf935df2a | MT             | MT/Cuiabá; MT/Várzea Grande             | 41.0  | 32 min 22 s       | 76                             | 1            | 0                     | True            |
| 1       | me60bb619c1 | BA             | BA/Irecê; BA/São Gabriel                | 36.0  | 59 min 3 s        | 37                             | 1            | 1                     | True            |
| 1       | m044c83d3da | SP             | SP/Itanhaém; SP/Peruíbe                 | 28.0  | 2 min 40 s        | 630                            | 1            | 1                     | True            |
| 1       | m16aa13695b | SP             | SP/Brodowski; SP/Jardinópolis           | 25.0  | 1 min 38 s        | 918                            | 1            | 1                     | True            |
| 1       | mc45fa08d6f | SP             | SP/Itaquaquecetuba; SP/Mauá             | 25.0  | 5 min 8 s         | 292                            | 0            | 0                     | True            |
| 1       | mc5d2970277 | PE             | PE/Paulista; PE/Recife                  | 18.0  | 8 min 32 s        | 127                            | 0            | 0                     | True            |
| 1       | mf72ca573f5 | GO             | GO/Aparecida De Goiânia; GO/Goiânia     | 18.0  | 5 min 9 s         | 210                            | 0            | 0                     | True            |
| 1       | m4f7393f721 | PE             | PE/Camaragibe; PE/São Lourenço Da Mata  | 13.0  | 1 min 6 s         | 709                            | 0            | 0                     | True            |
| 2       | m8de37414e0 | BA             | BA/Casa Nova; BA/Porto Seguro           | 850.0 | 0 min 21 s        | 145.714                        | 1            | 1                     | True            |
| 2       | m777666294d | MG             | MG/Belo Horizonte; MG/Oliveira          | 122.0 | 9h23              | 13                             | 0            | 0                     | True            |
| 2       | mc21f24c642 | ES             | ES/Alegre; ES/Guarapari                 | 103.0 | 0 min 38 s        | 9.758                          | 0            | 0                     | True            |
| 2       | med849a0ab3 | SP             | SP/Barueri; SP/Jacareí                  | 93.0  | 1 min 22 s        | 4.083                          | 0            | 0                     | True            |
| 2       | m46241d4a6f | ES             | ES/Santa Teresa; ES/Vila Velha          | 68.0  | 11 min 26 s       | 357                            | 0            | 0                     | True            |
| 2       | mf4254eb1b5 | PR             | PR/Campo Largo; PR/Lapa                 | 61.0  | 7 min 31 s        | 487                            | 0            | 0                     | True            |
| 2       | m31f2ff907b | PI             | PI/Buriti Dos Montes; PI/Milton Brandão | 54.0  | 1 min 20 s        | 2.430                          | 1            | 1                     | True            |
| 2       | mbeb0af6cdb | MG             | MG/Pai Pedro; MG/Porteirinha            | 45.0  | 9h03              | 5                              | 0            | 0                     | True            |
| 2       | m1b2d2de647 | MA             | MA/Fortuna; MA/São Domingos Do Maranhão | 40.0  | 24 min 17 s       | 99                             | 0            | 0                     | True            |
| 2       | mc8c160dfa6 | SP             | SP/Cajamar; SP/São Paulo                | 39.0  | 3 min 36 s        | 650                            | 0            | 0                     | True            |
| 2       | mb1c4d2f82c | MG             | MG/Porteirinha; MG/Riacho Dos Machados  | 38.0  | 9h36              | 4                              | 0            | 0                     | True            |
| 2       | m4cc440a09b | MG             | MG/Porteirinha; MG/Riacho Dos Machados  | 38.0  | 9h24              | 4                              | 0            | 0                     | True            |
| 2       | mcb1a9f5423 | SP             | SP/Santa Maria Da Serra; SP/São Pedro   | 23.0  | 4 min 4 s         | 339                            | 0            | 0                     | True            |
| 2       | m80fc9c16dd | CE             | CE/Fortaleza; CE/Maracanaú              | 19.0  | 2 min 40 s        | 428                            | 0            | 0                     | True            |
| 2       | me33d48a1c5 | BA             | BA/Jaguaripe; BA/Nazaré                 | 18.0  | 0 min 30 s        | 2.160                          | 0            | 0                     | True            |
| 2       | mf16e842778 | SP             | SP/Arujá; SP/Santa Isabel               | 13.0  | 3 min 45 s        | 208                            | 0            | 0                     | False           |

## As seções com título repetido votaram diferente?

Cada seção comparada com as outras seções do mesmo local de votação (efeito fixo por local, erro-padrão agrupado por município), com a % de Lula (Lula ÷ (Lula + Flávio)) dos dois turnos. Se a repetição do título tivesse mudado votos, a diferença apareceria no turno em que ela aconteceu e não no outro.

| seções com título repetido no   | % Lula medida no   | diferença (pontos)   | IC 95%        |
|:--------------------------------|:-------------------|:---------------------|:--------------|
| 1º turno (10.818 seções)        | 1º turno           | 0.07                 | -0.02 a +0.16 |
| 1º turno (10.818 seções)        | 2º turno           | 0.05                 | -0.04 a +0.13 |
| 2º turno (6.121 seções)         | 1º turno           | 0.09                 | -0.04 a +0.22 |
| 2º turno (6.121 seções)         | 2º turno           | 0.15                 | +0.02 a +0.27 |

Para as seções com título repetido no 2º turno, o desvio em relação ao previsto pelo 1º turno da própria seção, nas mesmas seis especificações usadas nas outras verificações. O efeito máximo no saldo é o limite superior do intervalo aplicado aos votos válidos dessas seções, nos dois sentidos (ganho de um é perda do outro).

| especificação               | desvio (pontos)   | IC 95%          | efeito máximo no saldo (votos)   |
|:----------------------------|:------------------|:----------------|:---------------------------------|
| linear, nacional            | 0.097             | +0.010 a +0.184 | 5.791                            |
| linear, nacional, ponderado | 0.099             | +0.014 a +0.185 | 5.820                            |
| linear, dentro da UF        | 0.055             | -0.021 a +0.131 | 4.126                            |
| linear, dentro do município | 0.015             | -0.045 a +0.074 | 2.345                            |
| logit, nacional             | 0.064             | -0.016 a +0.144 | 4.546                            |
| logit, dentro do município  | 0.006             | -0.050 a +0.061 | 1.927                            |

No pior caso, 5.820 votos de saldo, contra uma margem de 4.430.191.

## Logs sem registro de mesário no dia

| turno   | motivo             | logs   |
|:--------|:-------------------|:-------|
| 1       | sem mesário no dia | 204    |
| 2       | sem mesário no dia | 89     |

