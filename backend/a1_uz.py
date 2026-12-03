# PDF dagi tartib raqami | O'zbekcha tarjima.  Sarlavha/bo'sh qatorlar yo'q.
UZ_RAW = """
1|Savollar bormi?
2|Iltimos, jim o'tiring
3|Buni takrorlay olasizmi?
4|Kitobingizni yoping
5|... inglizcha qanday aytiladi?
6|Bilmayman
7|Tushunmadim
8|Audioni tinglang
9|Doskaga qarang
10|Kitobingizni oching
11|Matnni o'qing
12|Inglizcha gapiring
13|Juftlikda suhbatlashing
14|Sahifani oching
15|Bu so'z nimani anglatadi?
16|Gap yozing
19|Salom
20|Ismingiz nima?
21|Men ... / Mening ismim ...
23|Familiya
25|Va sen-chi?
26|Xayr
27|Xayrli kun
28|Xayrli kech
29|Xayrli tong
30|Xayr, ko'rishguncha
31|Ajoyib!
32|Kuningiz yaxshi o'tsin
33|Salom
34|Salom
35|Ishlaringiz qalay?
36|Ahvollaring qalay?
37|Yaxshiman
38|Yaxshiman
39|Juda yaxshiman
40|Tanishganimdan xursandman
41|Yomon emas
42|Unchalik emas
43|Ko'rishguncha
44|Keyinroq ko'rishamiz
45|Ertagacha
46|O'zingizni asrang
47|Rahmat
48|Rahmat
49|Bu
50|Yangiliklar nima?
51|Siz ham
53|Miss (turmushga chiqmagan ayol)
54|Janob
55|Xonim (Mrs)
56|Xonim (Ms)
58|...da (joy oldidan)
59|Chaqirmoq (ism berish)
60|Sinf
61|Sinfdosh
62|Kollej
63|Ajoyib
64|Do'st
65|Bu yerda
66|Kasalxona
67|Yo'q
68|Restoran
69|Maktab
70|Shunday qilib
71|Talaba
72|Ishsiz
73|Ha
75|Aktyor / aktrisa
76|Arxitektor
77|Avtobus haydovchisi
78|Bosh oshpaz
79|Tish shifokori
80|Shifokor
81|Elektrik
82|O't o'chiruvchi
83|Hamshira
84|Politsiya xodimi
85|Kotiba
86|O'qituvchi
87|Ofitsiant / ofitsiantka
89|Kechirasiz
90|Hammasi joyida
91|Rostdanmi?
92|Xo'sh, ...
93|Sen-chi? / Siz-chi?
94|Nima ish qilasiz?
96|Yosh
97|Xiyobon
98|Chiroyli
99|Eng yaqin do'st
100|Vizitka
101|Xonadosh
102|Uy
103|Kasal
104|Mobil telefon
105|Qo'shni
106|Yangi
107|Yaxshi
108|Ofis
109|Eski
110|Anavi yerda
111|Surat
112|Yo'l / Ko'cha
113|Yubormoq
114|Ko'cha
115|Olmoq
116|Bugun
118|Noldan yuzgacha
120|Necha yoshdasiz?
121|Men ... yoshdaman
122|Bilaman
123|Aniq / Tushunarli
124|Manzilingiz qanday?
125|Elektron pochtangiz qanday?
126|Telefon raqamingiz qanday?
128|Lekin
129|Bosh harf
130|Ism
132|Argentina – argentinalik
133|Avstraliya – avstraliyalik
134|Braziliya – braziliyalik
135|Kanada – kanadalik
136|Xitoy – xitoylik
137|Misr – misrlik
138|Fransiya – fransuz
139|Vengriya – venger
140|Irlandiya – irlandiyalik
141|Italiya – italyan
142|Meksika – meksikalik
143|Peru – perulik
144|Polsha – polyak
145|Rossiya – rus
146|Ispaniya – ispan
147|Buyuk Britaniya – britaniyalik
148|AQSH – amerikalik
149|Turkiya – turk
151|Harflab aytib bering ...
152|Men ...da yashayman
153|Qayerdansiz?
154|Men ...danman
157|Ryukzak
158|Papka
159|Daftar
160|Ruchka
161|Qalam
162|Ranglar
163|Qora
164|Ko'k
165|Jigarrang
166|Yashil
167|To'q sariq
168|Pushti
169|Binafsha
170|Qizil
171|Oq
172|Sariq
174|... qanday rangda?
175|Sevimli rangingiz qanday?
178|Katta
179|O'g'il bola
180|Bola – bolalar
181|Qiz bola
182|Bola
183|Erkak
184|Uylangan / turmush qurgan
185|Otasining ismi
186|Yagona
187|Turmush qurmagan
188|Kichik
189|Ayol
190|Oila
191|Chaqaloq
192|Aka-uka
193|Dada
194|Qiz (farzand)
195|Ota
196|Bobo
197|Buvi
198|Bobo va buvi
199|Er
200|Oyi
201|Ona
202|Ota-ona
203|Opa-singil
204|O'g'il (farzand)
205|Xotin
206|Iboralar
207|Aka-ukalaringiz yoki opa-singillaringiz bormi?
208|Men yagona farzandman
209|Ismingiz nima edi?
210|Kim ...?
211|Ha
213|Atrofida
214|Doim
215|Ajoyib / hayratlanarli
216|Arzon
217|Kecha-kunduz
218|Qimmat
219|Film / kino
220|O'yin
221|Juda ko'p
222|Musiqa
223|Albatta
224|Rasm
225|Qo'shiq
226|Dahshatli
227|Poyezd
228|Ish
230|Kamera
231|Audio yozuv (CD)
232|DVD
233|Qurilma / gadjet
234|Quloqchin
235|Internet
236|Klaviatura
237|Noutbuk
238|MP4 pleyer
239|Kompyuter
240|Ekran
241|Smartfon
242|Planshet
243|Fleshka (USB xotira)
245|Men uni o'zim bilan olib yuraman
246|Menga yoqadi
247|Men yaxshi ko'raman
248|Menimcha
251|Jahli chiqqan
252|Sumka
253|Ikkalasi
254|Cho'tka
255|Avtomobil / Mashina
256|Saqich
257|Lug'at
258|ID karta
259|Ichida
260|Kalit
261|Jurnal
262|Tashqarida
263|Quyosh ko'zoynagi
264|Chipta
265|Salfetka
266|Soyabon
267|Hamyon
268|Qo'l soati
270|Bular / anavilar nima?
271|Bu / anavi nima?
272|Kimning ...?
273|Siz haqsiz
275|Shuningdek
276|Boshqa
277|Narsa
279|Sariq sochli
280|To'lagina
281|Qora / to'q
282|Ko'zlar
283|Xushsurat
284|Kulrang
285|Soch
286|Kelishgan
287|20–30 yoshlarda
288|Uzun
289|O'rtacha bo'yli
290|O'rtacha uzunlikdagi
291|O'rta yoshli
292|Ortiqcha vaznli
293|Qisqa / past bo'yli
294|Ozg'in
295|Baland bo'yli
296|Universitet
297|Yosh
300|Ish kunlari
301|Dam olish kunlari
302|Hafta kunlari
303|Dushanba
304|Seshanba
305|Chorshanba
306|Payshanba
307|Juma
308|Shanba
309|Yakshanba
311|Hammasi
312|Shokolad
313|Kofe
314|Kruassan / bulochka
315|Turli
316|Erta
317|Tugatmoq
318|Uchun
319|Ma'ruza
320|Kutubxona
321|Qilmoq / yasamoq
322|Do'kon
323|Boshlamoq
324|Bilan
326|Keyin
327|Tushdan oldin (a.m.)
328|...da (vaqt/joy)
329|Har kuni
330|...dan ...gacha
331|Yarim
332|Yarim tun
333|Peshin
334|Soat (aniq vaqt)
335|O'tib
336|Tushdan keyin (p.m.)
337|Chorak
338|Keyin / so'ng
339|Soat necha?
341|Uyga qaytmoq
342|Uyg'onmoq / turmoq
343|Uxlashga yotmoq
344|Ishga / maktabga bormoq
345|Darsga qatnashmoq
346|Dush qabul qilmoq
347|Nonushta / tushlik / kechki ovqat qilmoq
348|O'qimoq
349|Televizor ko'rmoq
350|Ishlamoq
352|Haqiqatan ham
353|Umuman
354|To'p
355|Zerikarli
356|Kelmoq
357|O'yin-kulgi
358|Yomon ko'rmoq
359|Muhtoj bo'lmoq
360|Park
361|Sovg'a
362|Chiroyli
363|Haqiqatan
364|Yugurish uchun poyabzal
365|Birga
366|Juda ko'p
368|Yengil atletika bilan shug'ullanmoq
369|Gimnastika bilan shug'ullanmoq
370|Boulingga bormoq
371|Velosipedda sayr qilmoq
372|Yugurishga bormoq
373|Suzishga bormoq
374|Basketbol o'ynamoq
375|Futbol o'ynamoq
376|Regbi o'ynamoq
377|Stol tennisi o'ynamoq
378|Tennis o'ynamoq
379|Voleybol o'ynamoq
381|Kechirasiz
382|Keling, ... (o'ynaymiz)
384|Bu yaxshi g'oya
385|Tushunyapsiz-ku ...
387|Bir kunda
388|Ko'p
389|Yolg'iz
390|...da yaxshi bo'lmoq
391|Oldin
392|Tekshirmoq
393|Hamkasb
394|Oson
395|Ayol (jinsi)
396|Topmoq
397|Qiyin
398|Soat (60 daqiqa)
399|Yaqinda
400|Erkak (jinsi)
401|Muammo
402|Bir xil
403|Sotmoq
404|Jiddiy
405|Jamoa
406|Urinib ko'rmoq
408|Kofe ichgani bormoq
409|Xarid qilgani bormoq
410|O'yinga (matchga) bormoq
411|Kinoga bormoq
412|Sport zalga bormoq
413|Do'stlar bilan vaqt o'tkazmoq
414|Musiqa tinglamoq
415|Video o'yinlar o'ynamoq
416|Gazeta o'qimoq
418|Bo'sh vaqtimda
419|Qachon
421|Kanal
422|Mashq qilmoq
423|Qiziqish
424|Yugurmoq
425|Uyda qolmoq
426|Yugurish yo'lakchasi
427|Teledasturlar jadvali
429|Tok-shou
430|Hujjatli film
431|O'yin ko'rsatuvi
432|Komediyali serial
433|Serial
434|Sport
435|Iste'dodlar shousi
436|Yangiliklar
437|Ob-havo
439|Qanday teledasturlar ...?
440|Soat nechada efirga chiqadi?
441|Hozir nima ko'rsatilyapti?
442|Qachon ...
446|Hammom
447|Yotoqxona
448|Oshxona
449|Mehmonxona
451|Konditsioner
452|Stul / o'rindiq
453|Lampa
454|Ko'zgu
455|Stol
457|Chunki
458|Sotib olmoq
459|Chidab bo'lmaydi
460|Toza
461|Iflos
462|Idish yuvish mashinasi
463|Pol
464|Mebel
465|Bog'
466|Yordam bermoq
467|Kech
468|Tartibsiz
469|Daqiqa
470|Aytmoq
471|Xohlamoq
473|Tozalamoq
474|Pishirmoq
475|Uy ishlarini qilmoq
476|Xarid qilmoq
477|Kir yuvmoq
478|Idish yuvmoq
479|Xarid qilgani bormoq
480|Changyutgich bilan tozalamoq
481|Maysani o'rmoq
482|Axlatni chiqarmoq
483|Changyutmoq
484|Mashinani yuvmoq
486|Doim
487|Odatda
488|Tez-tez
489|Ba'zan
490|Hech qachon
492|Tekshirib ko'rmoq
494|Soat (devor soati)
495|Eshik
496|Axlat chelagi
497|Gilamcha
498|Lavabo
499|O'tirmoq
500|Devor
501|Deraza
502|Mebel
503|Kreslo
504|Karavot
505|Kitob javoni
506|Kofe stoli
507|Ish stoli
508|Divan
510|Gaz plita
511|Muzlatgich
512|Pech
513|Kir yuvish mashinasi
515|Orqasida
516|Ichida
517|Oldida
518|Yonida
519|Ustida
520|Tagida
522|Arzimaydi
523|Yordam beray
524|Balki
525|Ehtimol
526|Ehtiyot bo'ling!
528|Qo'shimcha
529|Mebelli
530|Katta
531|E'tiroz bildirmoq
532|Zamonaviy
533|Hozir
534|Ijaraga olmoq
536|Orqa hovli
537|Balkon
538|Pastki qavat
539|Old hovli
540|Garaj
541|Ko'tarmoq / lift
542|Zina
543|Kiyim shkafi
545|Nechta ...?
546|Unchalik emas
547|Bu ajoyib eshitiladi!
549|Shahar
550|Shinam
551|Ikki kishilik karavot
552|Fantastik
553|Qavat
554|Mikroto'lqinli pech
555|Bir kishilik karavot
556|Manzara
557|Tartib sonlar
558|Birinchi
559|Ikkinchi
560|Uchinchi
562|Qaysi qavatda yashaysiz?
563|...da
564|Aniq qayerda?
567|Velosiped yo'lagi
568|Tadbirkor ayol
569|Shahar markazi
570|Shahar markazi
571|Uzoq
572|Tez
573|Sayohat qilmoq
574|Birovni yo'lda olib borib qo'ymoq
575|Pul
576|Yaqin
577|Mahalla
578|Odamlar
579|Boshlang'ich maktab
580|Jamoat transporti
581|Poyga
582|Radio
583|Aynan hozir
584|Bekat / vokzal
585|Suzmoq
586|O'ylamoq
587|Shahar
588|Yo'l tirbandligi
589|Foydalanmoq
590|Yurmoq
592|Mashina haydamoq
593|Velosiped haydamoq
594|Mototsikl haydamoq
595|Taksi olmoq
596|Avtobusga chiqmoq
597|Metroga chiqmoq
599|...ga qanday boriladi?
601|Xarita
602|To'xtamoq
603|Svetofor
604|Kutmoq
606|Aeroport
607|Bank
608|Kafe
609|Avtoturargoh
610|Kinoteatr
611|Mehmonxona
612|Yoqilg'i quyish shoxobchasi
613|Politsiya bo'limi
614|Savdo markazi
615|Supermarket
617|Orasida
618|Qarshisida
620|Pastga / yuqoriga yurmoq
621|To'g'ri yurmoq
622|...ga qanday borsam bo'ladi?
623|Chap / o'ng tomonda
624|...da chapga / o'ngga buriling
626|O'n daqiqalik yo'l
627|Xavotir olmang
628|... vaqt oladi
629|Yo'lni bilmoq
630|Muammo yo'q
632|Skameyka
633|Shisha
634|Olib kelmoq
635|Qo'ng'iroq qilmoq
636|Taksi
637|Avtomobil yukxonasidan savdo
638|Tozalamoq
639|Kiyim-kechak
640|Energiya
641|Atrof-muhit
642|To'siq
643|Bermoq
644|Axborot
645|Chiroqlar / yoritish
646|Tashkil etmoq
647|Bo'yamoq
648|Yerdan terib olmoq (axlat)
649|Ekmoq (o'simlik)
650|Plakat
651|Himoya qilmoq
652|Qo'ymoq
653|Qurmoq (to'siq)
654|Qayta ishlamoq
655|Qayta ishlash uchun axlat qutisi
656|Saqlamoq / tejamoq
657|Kran
658|Tashlab yubormoq
659|Tunuka banka
660|Daraxt
661|O'chirmoq
662|Ko'ngilli (volontyor)
663|Suv / sug'ormoq
664|Veb-sayt
666|Menimcha unday emas
667|Bunga ishonchim komil emas
669|Plyaj
670|Bino
671|A'lo
672|Mashhur
673|Baliq
674|Unutmoq
675|Sayr qilgani chiqmoq
676|Tarix
677|Muhim
678|O'rganmoq
679|...ga o'xshash
680|Ortiq
681|Rasm
682|O'ynamoq / pesa
683|Mashhur
684|Eslab qolmoq
685|Samokat
686|Turist
687|Tramvay
688|Tashrif buyurmoq
689|Yovvoyi hayvon
691|Akvarium
692|Qal'a / saroy
693|Bozor
694|Muzey
695|Stadion
696|Teatr
697|Hayvonot bog'i
699|...ni o'tkazib yubormang
700|...ni ko'rishning eng yaxshi yo'li
703|Ovqat
704|Pitsa
705|Salat
706|Sendvich
707|Sho'rva
708|Pomidor
710|Hamma turdagi
711|Mazali
712|Yemoq
713|Ayniqsa
714|Hatto
715|Sizga foydali
716|Biroq
717|Ovqat / taom
718|O'simlik
719|Vegetarian
721|Olma
722|Banan
723|Mol go'shti
724|Non
725|Sabzi
726|Pishloq
727|Tovuq go'shti
728|Bodring
729|Sut mahsulotlari
730|Tuxum
731|Meva
732|Oziq-ovqat mahsulotlari
733|Sharbat
734|Qo'zi go'shti
735|Salat bargi
736|Go'sht
737|Sut
738|Piyoz
739|Apelsin
740|Makaron
741|Ananas
742|Kartoshka
743|Guruch
744|Yengil ovqat
745|Bifshteks
746|Qulupnay
747|Sabzavotlar
748|Yogurt
750|Tayyor bo'lmoq
751|O'zgartirmoq
752|Xaridor
753|Desert
754|Ichmoq
755|Yaxshi ko'rinmoq
756|Buyurtma qilmoq / buyurtma
757|...siz
759|Olmali pirog
760|Tort
761|Kapuchino
762|Tovuq nagetslari
763|Qovurilgan kartoshka (fri)
764|Doljin
765|Muzqaymoq
766|Shashlik
767|Mayonez
768|Qo'ziqorin
769|Gorchitsa
770|Piyoz halqalari
771|Murch
772|Tuz
773|Alkogolsiz ichimlik
774|Shakar
775|Choy
776|Pomidorli ketchup
777|Orkinos (tunets)
778|Vanilin
780|Yana biror narsa?
781|Ichish uchun biror narsa?
782|Buyurtma berishga tayyormisiz?
783|Albatta.
784|Men ... istardim
785|Qo'rqamanki ...
786|Hammasimi?
787|Hammasi shu.
788|Buyurtma bermoqchimisiz?
789|Bunga qo'shib ...ni xohlaysizmi?
791|Javob bermoq
792|Uchrashuv
793|So'ramoq
794|Band
795|Ovqatlanish odatlari
796|Guruh
797|Sog'lom
798|Och
799|Fast-fud
800|So'rovnoma
801|Chanqagan
803|Pechenye
804|Chizkeyk
805|Shokolad plitkasi
806|Chips
807|Issiq shokolad
808|Limon
809|Sous
811|Bir xalta
812|Bir plitka
813|Bir shisha
814|Bir quti
815|Bir banka
816|Bir quti (karton)
817|Bir piyola
818|Bir stakan
819|Bir paket
820|Bir bo'lak
821|Bir konserva banka
823|Hammasi joyida
824|Menimcha
826|Turi
827|Davomida
828|Qovurilgan
829|O'z ichiga olmoq
830|Ko'p emas
831|O'tkazib yubormoq / sakramoq
832|An'anaviy
834|Pechda pishirilgan loviya
835|Pechda pishirilgan kartoshka
836|Sariyog'
837|Donli bo'tqa (xlopya)
838|Ponchik / bo'g'irsoq
839|Murabbo
840|Sutli kokteyl
841|Lag'mon
842|Omlet
843|Quymoq
844|Sirop
845|Qovurilgan non bo'lagi (tost)
846|Vafli
849|Internetda suhbatlashmoq
850|Elektron pochtani tekshirmoq
851|Ma'lumot / qo'shiq / film yuklab olmoq
852|Onlayn
853|Internetdan foydalanmoq
855|Qayta qo'ng'iroq qilmoq
856|Gul
857|Bitirish / tamomlash
858|Tezkor xabar almashish
859|Qo'ng'iroq qilmoq
860|Matnli xabar yubormoq
861|Janob
862|Skype
863|Bahor
864|Telefonda gaplashmoq
865|Ijtimoiy tarmoqdan foydalanmoq
867|Xabar qoldirsam bo'ladimi?
868|Kutib turing
869|Sizga qanday yordam bera olaman?
870|Hozir gaplasha olmayman
871|Aytgancha, men ...
872|Shunchaki hazillashyapman
873|... shu yerdami?
874|Eshiting ...
875|Ha (norasmiy)
877|Antivirus dasturi
878|Maydon / hudud
879|Batareya
880|Tiqilib qolmoq
881|Tugma
882|Quvvatlantirmoq
883|Parol kiritmoq
884|Ertalab birinchi navbatda
885|Sodir bo'lmoq
886|... bilan muammoga duch kelmoq
887|O'rnatmoq
888|Qoldirmoq / ketmoq
889|Qidirmoq
890|Hech narsa
891|Qog'oz
892|Bosmoq (tugmani) / matbuot
893|Chop etmoq
894|Printer
895|Dastur
896|Loyiha
897|Ko'rsatmoq
898|Kimdir
899|Biror narsa
900|Texnik xodim
901|Yoqmoq / o'chirmoq
902|Foydalanuvchi nomi
904|Yordam bera olamanmi / bera olasizmi?
905|Menga yordam bera olasizmi?
906|... qilishni bilmayman
907|Yordam kerakmi?
908|Katta rahmat
909|Baribir rahmat
910|Bu sizdan juda yaxshilik.
911|Siz uchun nima qila olaman?
912|Arzimaydi!
914|Butun dunyo bo'ylab
915|Deyarli
916|Va hokazo
917|O'q (strelka)
918|Chalg'ituvchi
919|Qiyin
920|Masalan
921|Qo'l
922|...ning o'rniga
923|Omadli
924|Ko'rsatmoq / ishora qilmoq
925|Viktorina
926|Oddiy
927|So'zlovchi
928|Texnologiya
929|Foydali
930|Foydalanuvchi
932|Bosmoq (sichqonchani)
933|Nusxa
934|Kesmoq
935|O'chirmoq
936|Hujjat
937|Fayl
938|Tugma / asosiy
939|Sichqoncha
940|Qo'ymoq (joylashtirmoq)
941|Saqlamoq
942|Tezkor tugmalar
944|Qaysi ...?
946|G'ashga tegadigan
947|Konsert
948|Qaror qilmoq
949|Imtihon
950|Bir muddat
951|Vaqtni yaxshi o'tkazmoq
952|Ichida
953|Baland ovozli
954|Tanaffus qilmoq
955|Bugun kechqurun
957|Havo bulutli
958|Sovuq
959|Issiq
960|Yomg'ir yog'yapti
961|Qor yog'yapti
962|Havo quyoshli
963|Iliq
964|Shamolli
965|Ob-havo qanday?
967|Baribir ...
968|Aziz ...
969|...-chi?
970|Hayot qalay?
971|Umid qilamanki, sen ...
972|Qiziqarli eshitiladi
973|Hozircha shu
974|Tez orada javob yozing
975|Sizniki ... (xat oxirida)
978|Xotira
979|Dam olish kuni / bayram
981|Avval
982|Hech bo'lmaganda
983|Zavqlanmoq
984|Uzoq vaqtdan beri
985|Shlyapa
986|Dahshatli
987|Kecha kechqurun
988|Kichkina
989|Bo'lak
990|Hamyon
991|Bo'lishmoq
992|Narigi tomon
993|Butun vaqt davomida
994|Xunuk / yoqimsiz
995|Kiymoq
996|Kecha
998|Rassom / artist
999|O'sha paytlarda
1000|Bo'lmoq / aylanmoq
1001|Asr
1002|Tanlamoq
1003|Dasturchi
1004|Amakivachcha / xolavachcha
1005|Bitiruvchi
1006|O'rta maktab
1007|O'qimoq / o'rganmoq
1008|O'rgatmoq
1009|Ming
1011|Rasm chizish / san'at
1012|Biologiya
1013|Kimyo
1014|Ingliz adabiyoti
1015|Geografiya
1016|Tarix
1017|Axborot texnologiyalari
1018|Matematika
1019|Jismoniy tarbiya
1020|Fizika
1022|Dunyo tor ekan!
1023|Qanday kutilmagan hol!
1024|Nega ...?
1025|Siz menga tanish ko'rinasiz
1027|Harakat qilmoq / rol o'ynamoq
1028|...yoshida
1029|Tug'ilmoq
1030|Boshlamoq
1031|Klassik
1032|Raqs
1033|Raqqos / raqqosa
1034|O'lmoq
1035|To'g'ridan-to'g'ri / yo'naltirmoq
1036|Direktor / rejissyor
1037|Tadqiq qilmoq
1038|Tadqiqotchi
1039|Ixtiro qilmoq
1040|Ixtirochi
1041|Roman
1042|Rassom
1043|She'r
1044|Shoir
1045|Nashr etmoq
1046|Kuylamoq
1047|Qo'shiqchi
1048|Hali ham
1049|Hikoya
1050|Muvaffaqiyatli
1051|Qishloq
1052|Yozuvchi
1054|Yopiq bo'lmoq
1055|Sindirmoq
1056|Avtobus bekati
1057|Mushuk
1058|Urilmoq / to'qnashmoq
1059|Dam olish kuni
1060|Yiqilmoq
1061|His qilmoq
1062|Xato ketmoq
1063|Baxtli
1064|Baxtsiz hodisaga uchramoq
1065|Urmoq
1066|Og'ritmoq / shikast yetkazmoq
1067|Oxirida
1068|Sakramoq
1069|Baxtimizga
1070|Trotuar
1071|G'amgin
1072|Uyg'onmoq
1074|Qo'l
1075|Quloq
1076|Barmoq
1077|Oyoq (kaft osti)
1078|Bosh
1079|Tizza
1080|Oyoq
1081|Og'iz
1082|Burun
1083|Tish
1085|Biror joyingizni sindirdingizmi?
1086|Qanday dahshat!
1087|Qanday baxtsizlik!
1088|Buni eshitib afsusdaman
1089|Voy, yo'q! Bu dahshat!
1090|Bechora
1091|Qanday kun bo'ldi!
1092|Nima bo'ldi?
1095|Milliard
1096|Ekstremal
1097|Million
1099|Ehtiyotkor
1100|Beparvo (oddiy uslub)
1101|Juda kichik / katta
1102|Ergashmoq / rioya qilmoq
1103|Rasmiy
1104|Boshida
1105|Sotuvchi
1107|Beysbolka
1108|Ko'ylak (ayollar)
1109|Pidjak
1110|Jinsi
1111|Sviter
1112|Ko'ylak (rubashka)
1113|Shortik
1114|Yubka
1115|Kostyum
1116|Futbolka
1118|Etik
1119|Tufli
1120|Krossovka
1121|Pul
1122|Sent
1123|Dollar
1124|Yevro
1125|Pens
1126|Funt
1128|Bu qancha turadi?
1129|Men ... o'lchamni kiyaman
1130|Buni (ularni) olaman
1131|... haqida nima deb o'ylaysiz?
1132|Qaysi o'lchamni kiyasiz?
1134|Astronomiya
1135|Yorqin
1136|Yaqin
1137|To'g'ri
1138|Kashf qilmoq
1139|Yer
1140|Mos kelmoq
1141|Galaktika
1142|Davom etmoq
1143|Mil
1144|Oy
1145|Harakatlanmoq
1146|Keyingi
1147|Buyum
1148|Sayyora
1149|Yetib bormoq
1150|Fan
1151|Osmon
1152|Quyosh sistemasi
1153|Yulduz
1154|Quyosh
1155|Teleskop
1156|Harorat
1157|Noto'g'ri
1159|Asrab olmoq
1160|Natijada
1161|Tirmashib chiqmoq
1162|Vayron qilmoq
1163|Sovg'a qilmoq
1164|Yo'qolib ketish xavfi ostidagi turlar
1165|Voqea
1166|Fermadagi hayvon
1167|Fermer
1168|Mo'yna
1169|Yashash muhiti
1170|Baland
1171|Ovchi
1172|Yovvoyi tabiatda
1173|Qiziqarli
1174|Qo'shilmoq
1175|Saqlamoq
1176|O'ldirmoq
1177|Mahalliy aholi
1178|Yolg'iz
1179|Tog'
1180|Tashkilot
1181|Sabab
1182|Uyatchan
1183|Qor
1184|Qo'g'irchoq hayvon
1185|Suratga tushmoq
1187|Tuya
1188|Kiyik
1189|Delfin
1190|Fil
1191|Echki
1192|Gorilla
1193|Qoplon
1194|Sher
1195|Panda
1196|Qo'y
1197|Ilon
1198|Yo'lbars
1200|Roziman
1201|Rozi emasman
1203|Ozgina
1204|Rang-barang
1205|Xavfli
1206|Chuqur
1207|Jihoz
1208|Hayajonli
1209|Instruktor
1210|Xavfsiz
1211|Qo'rqib ketgan
1212|Qo'rqitmoq
1213|Ekstremal sport
1214|Deltaplanerizm
1215|Tog' velosipedida yurish
1216|Qoyaga chiqish
1217|Yelkanli qayiqda suzish
1218|Skuba-dayving
1219|Parashyutdan sakrash
1220|Serfing
1222|Taxmin qiling!
1223|Aslo
1226|Dam olish turlari
1227|Ryukzak bilan sayohat
1228|Plyaj yonida
1229|Chodirda dam olish (kemping)
1230|Dengiz kruizi
1231|Ekskursiya turi
1232|Chang'i sporti
1234|Samolyot
1235|Yetib kelmoq
1236|Reys / parvoz
1237|Muz xokkeyi
1238|Sayohat
1240|Bahor
1241|Yoz
1242|Kuz
1243|Qish
1245|Yanvar
1246|Fevral
1247|Mart
1248|Aprel
1249|May
1250|Iyun
1251|Iyul
1252|Avgust
1253|Sentabr
1254|Oktabr
1255|Noyabr
1256|Dekabr
1258|Bugun sana nechanchi?
1260|Zerikmoq
1261|Shikoyat qilmoq
1262|Taklifnoma
1263|Taklif qilmoq
1264|Ancha / birmuncha
1265|Charchagan
1266|Geografik xususiyatlar
1267|O'rmon
1268|Orol
1269|Ko'l
1270|Okean
1271|Daryo
1272|Dengiz
1273|Ta'til mashg'ulotlari
1274|Otkritka sotib olmoq
1275|Suvenir sotib olmoq
1276|Suv sportlari bilan shug'ullanmoq
1277|Baliq ovlashga bormoq
1278|Piyoda sayohatga bormoq
1279|Diqqatga sazovor joylarni ko'rmoq
1280|Mahalliy taomlarni tatib ko'rmoq
1282|Boshqa rejalarim bor
1283|Balki boshqa safar
1284|Birozdan keyin ko'rishamiz
1285|Taklif qilganingiz uchun rahmat
1286|Nega yo'q?
1288|Xorijda
1289|Maslahat
1290|Gulxan
1291|Kemping joyi
1292|Plastik karta
1293|Madaniyat
1294|Albatta
1295|Bilib olmoq
1296|Birinchi yordam to'plami
1297|Sayohatga chiqmoq
1298|Gugurt
1299|Zarur
1300|Pasport
1301|Muloqot lug'ati
1302|Dam beruvchi
1303|Uxlamoq
1304|Uyqu xaltasi
1305|Kuchli
1306|Masalan / ... kabi
1307|Chemodan
1308|Quyoshdan himoya losyoni
1309|Cho'milish kiyimi
1310|Chodir
1311|Birinchi marta
1312|Fonar
1313|Sayohatchi
1314|Viza
1315|Xavotirli
1317|Qancha vaqt ...?
1318|Ishonaman
1319|Ishonch hosil qilmoq
1321|Faol
1322|Ajoyib
1323|Barbekyu
1324|Qayiq
1325|Baliq ovlamoq
1326|Qulay
1327|O'yin maydonchasi
1328|Hayajonlangan
1329|Ulkan
1330|Rashkchi
1331|Yo'qotmoq
1332|Tabiat
1333|Mukammal
1334|Afzal ko'rmoq
1335|Dam olmoq
1336|Vaqt sarflamoq
1337|Quyosh botishi
1338|Basseyn
1339|Kit / akula
1340|Yutmoq / g'alaba qilmoq
"""

UZ = {int(a): b.strip() for a, b in (ln.split("|", 1) for ln in UZ_RAW.strip().splitlines() if "|" in ln)}
