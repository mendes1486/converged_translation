# Septuagint: Swete's edition

- Origin: https://github.com/nathans/lxx-swete, commit 26bad3eb42bba98471d154c954e36a6f30a0279d
  (derived from OpenGreekAndLatin/First1KGreek, tlg0527)
- Retrieved: 2026-12-20. `data/` is unmodified.
- Licence: text and annotations CC BY-SA 4.0 (upstream code is MIT; no code was copied).
- Format: one word per line, `book.chapter.verse word`. Word forms only, no lemmas. Chapters may be
  `prologue`, `iva`, `ivb`; verses may carry a letter suffix or be 0 (titles).

`text/` is derived by `python -m pipeline.lexicon`: one verse per line, `Book ch:v<TAB>words`, NFC.
In `text/` only, Latin capitals (and `o`) that stand in for identical-looking Greek letters are
replaced when this leaves no Latin letter in the word, and a separate breathing mark before a
capital is joined to it. Numbering is Swete's (Septuagint numbering, e.g. in the Psalms).

The data has uncorrected OCR errors: Λ or Δ read as Α or Δ (e.g. `ΔΟΓΟΣ`, `ΑΟΓΟΣ`), stray Latin
letters, footnote digits and apparatus signs. Unaccented capitals open many books. A search that
finds nothing does not show that a word is absent.

| File | Upstream path | SHA-256 |
|------|---------------|---------|
| 01.Genesis.txt | data/01.Genesis.txt | b5abf507f757de3c96f3e44944515dba46d6e5b9edd8e653d7ce6096588c5ce6 |
| 02.Exodus.txt | data/02.Exodus.txt | 4bb3c26c12eca623d9a046a9555b64d02ece86395e80fd0771bd6a73da544b3f |
| 03.Leviticus.txt | data/03.Leviticus.txt | 128bed9e2c43b66d66bd8346625b88a316e97f8beef52eddb951659e4b0889ea |
| 04.Numeri.txt | data/04.Numeri.txt | 0df68398862fdf9cba702d389cd35addde8a7e4abc242f65e4a2dc6087745d0a |
| 05.Deuteronomium.txt | data/05.Deuteronomium.txt | acd34130bb39d38761394187037519887c854beb4756213e86f71f3e4ac46a2d |
| 06.Josue.txt | data/06.Josue.txt | eed9d9f69c4d00d7a4f69b57b2363996534abaa032782a4e32a477df747e3718 |
| 08.Judices.txt | data/08.Judices.txt | cbd80deb4b5277f4677eed288e6c42286f50cb4ccb7d47656e543502785ad6a5 |
| 10.Ruth.txt | data/10.Ruth.txt | 74c76b5c6ce7e4743454012fb0d3d34b46422a3e763dca1ef072677c1f808ff2 |
| 11.Regnorum_I.txt | data/11.Regnorum_I.txt | c09643dab2d81c2ec1b9f79d3804ab6d2487dc0629e8a2a10dc1dd33f7360aa8 |
| 12.Regnorum_II.txt | data/12.Regnorum_II.txt | 328d750ec1d4e913d49f14d853cf7b5494a5fd97f27b2a429245e749a5a121c6 |
| 13.Regnorum_III.txt | data/13.Regnorum_III.txt | 4b129f8d93e675c87974581febbac076cf42cba65d044fede612afe6efb06ac7 |
| 14.Regnorum_IV.txt | data/14.Regnorum_IV.txt | 7303b2cd6ccdb6dab85a4db6c081f913a84ac15fe9b52c09b3e7a56a5a049859 |
| 15.Paralipomenon_I.txt | data/15.Paralipomenon_I.txt | fb7410ec4fc50e7be9c8bb9bf156f90bf5ae011490b47636be0554be5cead132 |
| 16.Paralipomenon_II.txt | data/16.Paralipomenon_II.txt | e9386c1e42b1b341af9bc5c70d531c3b55851ed1dcff7297afba0f39f6e8936b |
| 17.Esdras_A.txt | data/17.Esdras_A.txt | f6c5eb90525214da21f03fce1cef9aa27d8c953fc0ad1c3808a4923bd291141c |
| 18.Esdras_B.txt | data/18.Esdras_B.txt | d621cf1c1c9d5fc6b4c96aa1458e27c729f7d90afaff0eb826a6f7fb6a3dafd9 |
| 19.Esther.txt | data/19.Esther.txt | 1c0cddd3f52475f02041b629fd852aefbe3f7187de4767f22ca581a4d0df74b3 |
| 20.Judith.txt | data/20.Judith.txt | ba3754992acd36d62bb33deb9e55d36c0afff9a0bd85a0477a6faa6346d14b65 |
| 21.Tobias.txt | data/21.Tobias.txt | 8579c33a068422a483a0ed9f8a8c18ca4e47a939a8ed905cfeb781870fcd47a5 |
| 23.Machabaeorum_i.txt | data/23.Machabaeorum_i.txt | eadb7e31bef384a95c04f1e87215161e888adcb0a1eb7c3b8ad622538f21d2dd |
| 24.Machabaeorum_ii.txt | data/24.Machabaeorum_ii.txt | dfc6fa72df82fc9f7b7dddfba217bd9d23f594f2becbc842cea06ab67bef20e0 |
| 25.Machabaeorum_iii.txt | data/25.Machabaeorum_iii.txt | d25c51be1121d1bffa81f4ce9438c43f840aa3f8629be7fd903c0ca9434fda56 |
| 26.Machabaeorum_iv.txt | data/26.Machabaeorum_iv.txt | 1e5ff49eb9a28401d97a23f876e42ff51b07871c7d28dd8668608f6549f50146 |
| 27.Psalmi.txt | data/27.Psalmi.txt | d9a8fe86689e23c8b5b04d8edc857a1861362eccb03514e92560b7f048785e2e |
| 28.Odae.txt | data/28.Odae.txt | 4bf8082210d4564fca47c9914401346dc50b36ce606f8f5559b863c799b477b3 |
| 29.Proverbia.txt | data/29.Proverbia.txt | 2141b7c391b9573761693b099434f697707c90b6e2d34327cec428de9f4147cf |
| 31.Canticum.txt | data/31.Canticum.txt | 44bb7caeefcf5b71c7c20ac2703461588df00c7f53b92dd9cb6b4753140288bb |
| 32.Job.txt | data/32.Job.txt | 9ec5ee80fdb7d13ee50a570204500d07a250db49005244948b34b7ded7590420 |
| 33.Sapientia_Salomonis.txt | data/33.Sapientia_Salomonis.txt | 7cc9ee8002a4779df009da3882cc375326326e30fad7e0d08554de9cb1577d49 |
| 34.Ecclesiasticus.txt | data/34.Ecclesiasticus.txt | 2f7dc2f23fee709008d56c25d8bcd55f708bc8c0412872463c46dbde876b3482 |
| 35.Psalmi_Salomonis.txt | data/35.Psalmi_Salomonis.txt | c1fc63b38fa47c4122c748c25a00031072403622a4a8cf2c2028ce8404ac4855 |
| 36.Osee.txt | data/36.Osee.txt | 2395840e963c3ec4b1bae52f59fe6500c4fe89b12de290dff566eb60d1a45de9 |
| 37.Amos.txt | data/37.Amos.txt | 0381589d6b31fa0b7bf383ce84e03954922952884b06b29cf7bcf8962c0e394b |
| 38.Michaeas.txt | data/38.Michaeas.txt | 1730de10cf2c11a98558ec51766b6e75f313cdfae02961b64c50e8a3ad5a8c1d |
| 39.Joel.txt | data/39.Joel.txt | 82f9238818b107cf76ef9a85dbe3f7944b90b2916f5ba5e290e097c23084f03a |
| 40.Abdias.txt | data/40.Abdias.txt | f2b8a9677b1db371cd8b1d2e4a0b397368f3b8dcc49408ab4315cca159646901 |
| 41.Jonas.txt | data/41.Jonas.txt | bbb412a35e93837ffa5c86b2a2a82cf3d03004e486f9da2b99dc0067691ca803 |
| 42.Nahum.txt | data/42.Nahum.txt | 8d770110c51a202f704a3b8f12cf9006088e31bee1e507a09e3139e8b96a8430 |
| 43.Habacuc.txt | data/43.Habacuc.txt | a15ef89d9cda964dd30f9c89a8c2938f71dced39ba988335e2bee2015294f0f7 |
| 44.Sophonias.txt | data/44.Sophonias.txt | 750e4ced569de1b40b1b9729ec50cd36f494dc0d61a06f7552c47bf7ec510514 |
| 45.Aggaeus.txt | data/45.Aggaeus.txt | 5082f5767446b107cc06be42eacdf1130b0e2f676c263319bfed75d6a1ce9b70 |
| 46.Zacharias.txt | data/46.Zacharias.txt | 6d1c90bfc984ee5edec67185bf017c3fec4adeeee18f8584e0da2e86de84fc6a |
| 47.Malachias.txt | data/47.Malachias.txt | 658319fa9df4c1190f2fd311c0584069091f43034b407a373994758320f4f5be |
| 48.Isaias.txt | data/48.Isaias.txt | e552647fd45e3c06ee506659536be1193fc88779e2c225ee8d963f97ecd4c5e0 |
| 49.Jeremias.txt | data/49.Jeremias.txt | 65eb6935b8c739b4043193d3086b069065672bb3ae54f450b763691d4266e49b |
| 50.Baruch.txt | data/50.Baruch.txt | 7bfcb974fee799e9494e3db0892c6d28f90e90e20f5bb8ec6c2125fb263f0b65 |
| 51.Threni_seu_Lamentationes.txt | data/51.Threni_seu_Lamentationes.txt | 9954dfed87259610e3a13505b920c36d3f476a41f1e587c54bd25efa2538a91d |
| 52.Epistula_Jeremiae.txt | data/52.Epistula_Jeremiae.txt | 9259f2bf8f623730fe5c0ecb3c874c1433a71e3e8e38a48d3d4f51b5d1bbe587 |
| 53.Ezechiel.txt | data/53.Ezechiel.txt | 3cadcb2c2e714c5af7a937d253b545c9f5982b77811910870529bf9d5c5c3dd6 |
| 54.Susanna_translatio_Graeca.txt | data/54.Susanna_translatio_Graeca.txt | d2bb68ccf067fb56c89189a19e2a4c8ba3aa39ff2094597c3f49fcbbdef91d7a |
| 55.Susanna_Theodotionis_versio.txt | data/55.Susanna_Theodotionis_versio.txt | 6cda918133aac828d9bb80b1c2bc56ee8409bf242a916ef566e9c2a8e1e8c633 |
| 56.Daniel_translatio_Graeca.txt | data/56.Daniel_translatio_Graeca.txt | 7886e521a698af3fd2619b199fd2e1f1f6977bbd927ca66b79a3b50b64304c00 |
| 57.Daniel_Theodotionis_versio.txt | data/57.Daniel_Theodotionis_versio.txt | 4d9fbcabb7991a1cbab6e703e2a5b906a630424fa60dd0011cc9cf21fb01569f |
| 58.Bel_et_Draco_translatio_Graeca.txt | data/58.Bel_et_Draco_translatio_Graeca.txt | 32c0d1d26d98cd93ceb57ba3b82f6ef9352deae12a79d17da2e03fb44f0d4df5 |
| 59.Bel_et_Draco_Theodotionis_versio.txt | data/59.Bel_et_Draco_Theodotionis_versio.txt | 53158038827e0b0d1c288ad7f9a759632d9a0cf5ab6bf7852d4211181e919f72 |
