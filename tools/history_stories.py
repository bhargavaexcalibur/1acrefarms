"""The 14 History stories (24-12-2026). Text only: facts come from the approved reel captions and their checked sources
(docs/marketing/video/history/HIST_*_caption.md). Never suggest a pack comes from anywhere but the origin printed on it.
tools/build_history.py turns this file into /history/. To add a later part: one more row in "parts" and its cover.
"dish" = (words in "cook", recipe slug): the words that link to the recipe. "cover" = the part whose cover stands for the story on
the hub and in "next story" (the first part when missing). "share" = the share heading (SHARE when missing). "spice" = the list
"Stories by spice" on the hub. "town" = the name in the row of towns under the hub's heading."""

KISTNA = ("Gordon Mackenzie, A Manual of the Kistna District (1883)", "https://archive.org/details/amanualkistnadi00mackgoog")
VIZAG = "https://en.wikisource.org/wiki/Page:Vizagapatam.djvu/"
GAZ_CUDDAPAH = "https://archive.org/details/in.ernet.dli.2015.280832"
P1 = "https://commons.wikimedia.org/wiki/File:"

SHARE = "Know someone from there?"
STORIES = [
 dict(slug="narasaraopet", place="Narasaraopet and Palnadu", te="నరసరావుపేట · కోటప్పకొండ",
  h1="Narasaraopet: Atluru, Kotappakonda and Kondaveedu",
  title="Narasaraopet History: Kotappakonda and Kondaveedu | 1acrefarms",
  desc="How Atluru became Narasaraopet, the prabhas of Kotappakonda, Shivaratri 1909, and why Phirangipuram may be named after cannons. Four short reels.",
  lede="Every pack we make carries one word: Narasaraopet. This is our town’s story, with the hill and the fort beside it.",
  buy="ALL", packs=[], recipes=["andhra-kodi-kura", "gongura-pachadi"], guides=["sannam-vs-teja-chilli"],
  parts=[
   ("narasaraopet-p1", "-ZekmkgBpqk", "How Atluru became Narasaraopet", "A raja, a fort and a new name."),
   ("narasaraopet-p2", "3H_hIt4I43U", "Kotappakonda prabhalu", "Bamboo vows that grew into towers of light."),
   ("narasaraopet-p3", "Jsey6J8xXR8", "Shivaratri 1909, the night the hill rose", "Cries of Vande Mataram on Kotappakonda."),
   ("narasaraopet-p4", "4Ve8UfsJu3w", "Kondaveedu and the town of cannons", "Two old answers for one name: Phirangipuram.")],
  text=[
   ("What was Narasaraopet called before?", [
    "Our town was once called Atluru. A raja, Narasa Rao, gave it his name. The Kistna District Manual of 1883 describes his palace: five storeys, inside a fort strong enough to hold off the Pindari raiders in 1816. By 2015 the palace had fallen to ruin, and today it is gone. The name stayed."]),
   ("What are the prabhas of Kotappakonda?", [
    "Kotappakonda stands about 13 km from our town, and every Maha Shivaratri the villages around bring prabhas to it. In 1883 the Manual wrote of light coloured flags, some of them stretched over large frames and drawn on carts by teams of oxen.",
    "They began as promises. When a bull or a child fell sick, a farmer vowed to walk to the hill with a prabha. A 1953 memoir remembers frames of bamboo about ten feet tall, covered in coloured cloth. Now cranes raise towers of light."]),
   ("What happened at Kotappakonda in 1909?", [
    "On Shivaratri night in 1909 the police fired at a farmer’s bulls. The hill rose with cries of “Vande Mataram”, and the palm-leaf police shed burned. Many were jailed, and ballads were made about that night. On 1 April 1909 a member of the House of Commons in London asked about “the recent riots at Guntur”."]),
   ("Is Phirangipuram named after cannons?", [
    "Below the Kondaveedu hills, the Reddy kings’ old capital, sits Phirangipuram. In Telugu, phirangi (ఫిరంగి) is a cannon. The 1883 Manual gives two answers and does not choose: an old legend about cannon fired from the hill, or the “Feringhis”, the French troops quartered at Kondaveedu from the 1750s.",
    "Guns did climb that hill once. In 1579 a Golconda general dragged his cannon up to batter the walls of the fort."])],
  cook="All seven of our packs are packed right here in Narasaraopet.",
  spice="Our town", town="Narasaraopet", cover="narasaraopet-p2", share="Send this story to someone",
  sources=[(KISTNA[0] + ", pp. 31, 161, 176-177, 196-197 and 317-318", KISTNA[1]),
   ("Imperial Gazetteer of India, vol. XVIII (1908), p. 373", None),
   ("Sarojini Regani, Highlights of the Freedom Movement in Andhra Pradesh, pp. 40-42", None),
   ("House of Commons debate, 1 April 1909, “Riots at Guntur”", "https://api.parliament.uk/historic-hansard/commons/1909/apr/01/riots-at-guntur-mr-kersharps-action"),
   ("K. N. Kesari, Chinnanati Muchchatlu (1953), a memoir", None),
   ("Palnadu district website (Kotappakonda, 13 km from the town)", "https://palnadu.ap.gov.in/religious-tourism/"),
   ("ETV Bharat, 24 February 2025 (cranes and towers of light at Kotappakonda)", "https://etvbharat.com/en/!bharat/mahashivratri-andhra-pradesh-kotappakonda-thirunallu-towering-beams-of-light-centuries-of-devotion-enn25022404115"),
   ("Photographs of the old fort and palace, 2015, Wikimedia Commons", "https://commons.wikimedia.org/wiki/Category:Narasaraopet_Rajagari_Fort"),
   ("C. P. Brown, A Telugu-English Dictionary (1903), p. 861", None)]),

 dict(slug="nizamabad-turmeric", place="Nizamabad", te="ఇందూరు · నిజామాబాద్",
  h1="Nizamabad: Induru, Bathukamma and a turmeric town",
  title="Nizamabad History: Induru, Bathukamma and Turmeric | 1acrefarms",
  desc="Why Ammamma still says Induru, how Gauramma is shaped from pasupu at Bathukamma, and what grows around Nizamabad. Three short reels.",
  lede="One hometown with two names, a goddess shaped from turmeric, and a market yard that turns yellow from January to April.",
  buy="TURM", packs=["TURM", "SANN", "CASH", "TEJA"], recipes=["nimmakaya-pulihora", "tomato-pappu"], guides=["turmeric-adulteration-test"],
  parts=[
   ("nizamabad-p1", "uwZr2UseyTo", "Why Ammamma still says Induru", "The station board says Nizamabad. At home it is still Induru."),
   ("nizamabad-p2", "boxnmjiTtE8", "Bathukamma, Gauramma and the turmeric town", "Rings of flowers, and on top a goddess shaped from pasupu."),
   ("nizamabad-p3", "_h8jmGBXrRU", "Pasupu danchadam, and the variety that leads", "The rolu, the rokali and the songs before a pelli.")],
  text=[
   ("Why does Nizamabad have two names?", [
    "Ammamma still says Induru (ఇందూరు). The station board says Nizamabad (నిజామాబాద్). Legend gives the old name to a king of long ago, but the stories do not agree on which king.",
    "The records are clearer. The Imperial Gazetteer of 1909 says that in 1905 “the name of Indur District has been changed to Nizamabad”. The same book lists what Indur traded: rice, cotton, chillies, jaggery and tamarinds among other things. Turmeric is not on that list."]),
   ("Who is Gauramma at Bathukamma?", [
    "On Bathukamma (బతుకమ్మ) evenings the flowers go up in rings, row on row. On top sits Gauramma (గౌరమ్మ), the goddess shaped from pasupu.",
    "The turmeric itself has a long road. It is dug, boiled and dried in the sun. Each January the dried turmeric starts to reach the market yard at Nizamabad, and the heaps keep growing till April. In 2025 the National Turmeric Board opened its headquarters in the town."]),
   ("What is pasupu danchadam?", [
    "Before a pelli, families gather to pound turmeric. Pasupu danchadam (పసుపు దంచడం) marks the start of the wedding, with the rolu and rokali, the songs and the laughter.",
    "And what grows in the fields around Nizamabad? One variety leads. Researchers at the horticulture university say over 80 per cent of the turmeric there is a variety called “Erra Guntur” (ఎర్ర గుంటూరు)."])],
  cook="Tonight: nimmakaya pulihora, one of the rice dishes of Saddula Bathukamma. A pinch of pasupu, a handful of cashews in the tempering, and the rice turns golden.",
  dish=("nimmakaya pulihora", "nimmakaya-pulihora"), spice="Turmeric", town="Nizamabad", cover="nizamabad-p2",
  sources=[("Imperial Gazetteer of India, Provincial Series: Hyderabad State (1909), pp. 122-123 and 127", "https://archive.org/details/provincialseries00mirzuoft"),
   ("Deccan Chronicle reports on Bathukamma (2022) and on arrivals at the Nizamabad yard", None),
   ("Telangana Today, 2024 (pasupu danchadam) and 5 June 2025 (varieties grown around Nizamabad)", None),
   ("National Turmeric Board: opened in January 2025, headquarters at Nizamabad", None)]),

 dict(slug="turmeric", place="Palnadu and Guntur", te="పసుపు · పసుపు కుంకుమ",
  h1="Turmeric: a 4,500-year-old pot, Pasupu Ganapati and pasupu kumkuma",
  title="History of Turmeric in India: Pasupu Kumkuma, Nalugu | 1acrefarms",
  desc="Turmeric traces in a Harappan cooking pot about 4,500 years old, why Pasupu Ganapati comes first, and what pasupu kumkuma means. Three short reels.",
  lede="How old is Amma’s pinch of pasupu? Older than you would think.",
  buy="TURM", packs=["TURM"], recipes=["tomato-pappu", "pasupu-paalu"], guides=["turmeric-adulteration-test", "hill-turmeric-vs-turmeric"],
  parts=[
   ("turmeric-p1", "Sho5smUEU9s", "Turmeric traces in a 4,500-year-old pot", "What archaeologists found in a cooking pot at Farmana."),
   ("turmeric-p2", "T_vQMd3Wauc", "Why pasupu comes first", "Pasupu Ganapati, nalugu and talambralu."),
   ("turmeric-p3", "ufYOQ_gpAVY", "Pasupu kumkuma, in a court judgment", "The gift whose name Andhra’s courts know.")],
  text=[
   ("How old is turmeric in Indian kitchens?", [
    "At Farmana, a Harappan site in today’s Haryana, archaeologists found a cooking pot about 4,500 years old. In the residue inside it were traces of turmeric, and of ginger. The study was published in the journal Antiquity in 2010.",
    "That is as far as the evidence goes: traces of turmeric in a pot, not a recipe. Still, it is the same yellow that is in Amma’s pot today."]),
   ("Why is Pasupu Ganapati worshipped first?", [
    "On a festival morning Amma mixes pasupu with a little water and shapes a small cone on a betel leaf. That is Pasupu Ganapati (పసుపు గణపతి), always first.",
    "At weddings turmeric is the first touch too: nalugu, the turmeric paste rubbed on the bride and the groom. Then come talambralu, rice mixed with pasupu and showered over the couple.",
    "In Guntur district, Duggirala (దుగ్గిరాల) is one of India’s big turmeric trading yards, and a local turmeric even carries its name."]),
   ("What does pasupu kumkuma mean?", [
    "On her wedding day a daughter is given pasupu-kumkuma (పసుపు-కుంకుమ), turmeric and vermilion, as a blessing for her new home. Sometimes the gift that carried this name was land.",
    "In 1979 the Andhra Pradesh High Court heard the case of a landholder with three daughters and no sons, who had given land to two of them “at the time of marriage as Pasupu Kumkuma”, in the judgment’s own words."])],
  cook="Tonight: tomato pappu. One pinch of pasupu in the pot, a small tempering, and the dal turns gold.",
  dish=("tomato pappu", "tomato-pappu"), spice="Turmeric", share="Send this story to someone",
  sources=[("A. Kashyap and S. Weber, on starch grains from Farmana, Antiquity (2010)", "https://www.antiquity.ac.uk/projgall/kashyap326/"),
   ("Turmeric market outlook 2023-24, Acharya N. G. Ranga Agricultural University (Duggirala among the main trading yards)", None),
   ("Andhra Pradesh High Court, C.R.P. Nos. 3151, 4004, 2221 and 2274 of 1978, decided 27 April 1979 (AIR 1980 AP 139)", "https://www.casemine.com/judgement/in/5608f6d7e4b014971113e821"),
   ("Pasupu Ganapati, nalugu and talambralu: Telugu family custom", None)]),

 dict(slug="rayalaseema", place="Rayalaseema", te="రాయలసీమ · గండికోట",
  h1="Rayalaseema: its name, Gandikota fort and the daily sangati",
  title="Why Is It Called Rayalaseema? Name and Gandikota | 1acrefarms",
  desc="How the Ceded Districts became Rayalaseema in 1928, what Tavernier saw at Gandikota in 1652, and what people ate every day. Three short reels.",
  lede="A name chosen at a meeting, a fort above a gorge, and a plate of millet with chillies.",
  buy="TEJA", packs=["TEJA", "CBEL"], recipes=["vellulli-kaaram", "kodi-vepudu"], guides=["sannam-vs-teja-chilli"],
  parts=[
   ("rayalaseema-p1", "Ke0ZZNQD5ys", "Why is it called Rayalaseema?", "A public meeting in Nandyal, November 1928."),
   ("rayalaseema-p2", "vcu1oUyIuAY", "Gandikota, the fort above the gorge", "What the traveller Tavernier saw in 1652."),
   ("rayalaseema-p3", "bPFTgEgJvQU", "What Rayalaseema ate every day", "Rice was God’s food. The daily meal was millet.")],
  text=[
   ("Why is it called Rayalaseema?", [
    "In 1800 the Nizam handed Anantapur, Bellary, Cuddapah and part of Kurnool to the English, to pay for a force of soldiers. For over a century the region was known as the “Ceded Districts”, the lands that were given away. Sir Thomas Munro was their first Collector.",
    "In November 1928, at a public conference in Nandyal, a new name was proposed: Rayala Seema, the land of the Rayas, the Vijayanagara kings whose capital was Hampi. The name is credited to the scholar Chilukuri Narayana Rao."]),
   ("What does Gandikota mean?", [
    "The name says it: gandi, a gorge, and kota, a fort. Below it runs the Penna. In the days of the Vijayanagara kings, Gandikota sima was a district of its own.",
    "In 1652 the French traveller Jean-Baptiste Tavernier climbed up to the fort. He wrote of “a fearful precipice, at the base of which runs a large river”, and of a small plain on top, “sown with rice and millet” and watered by springs. The fort’s old granary still stands."]),
   ("What did people eat every day?", [
    "The Cuddapah gazetteer of 1915 says rice was eaten only on special occasions. Villagers in the north-west of the district called it devuni bhojanam, God’s food, “which sufficiently indicates the rarity of its use”.",
    "The daily meal was millet: jonna in one place, ragi in another, and in the black-soil country “cholam pudding garnished with chillies”. Simple plate, fierce heart."])],
  cook="Tonight: hot sangati, a spoon of Teja karam crushed with garlic and salt beside it, and a small piece of cane bellam to finish. Teja is extra hot, so start small.",
  dish=("Teja karam crushed with garlic and salt", "vellulli-kaaram"), spice="Chilli", town="Rayalaseema", cover="rayalaseema-p2",
  sources=[("Madras District Gazetteers: Cuddapah (1915), pp. 61-62 and 191-192", GAZ_CUDDAPAH),
   ("W. Francis, Madras District Gazetteers: Anantapur (1905), p. 23", "https://archive.org/details/dli.ernet.177159"),
   ("J.-B. Tavernier, Travels in India, translated by V. Ball (1889), vol. 1, p. 284", "https://archive.org/details/travelsinindia01tave"),
   ("Kadapa district website (Gandikota and its granary)", "https://kadapa.ap.gov.in/tourist-place/gandikota/"),
   ("The Hindu, “The birth of Rayalaseema”; Deccan Chronicle, 9 February 2019", None)]),

 dict(slug="atreyapuram-putharekulu", place="Godavari delta", te="ఆత్రేయపురం · పూతరేకులు",
  h1="Atreyapuram putharekulu: paper made from rice and fire",
  title="Atreyapuram Putharekulu: History of the Paper Sweet | 1acrefarms",
  desc="How rice becomes paper on a hot clay pot in Atreyapuram, whether bellam or sugar came first, and how pilgrims carried the sweet home. Three short reels.",
  lede="Remember paper you could eat? Sheets of rice so thin that you can read through them.",
  buy="CBEL", packs=["CBEL", "CASH"], recipes=["paramannam", "bellam-pongali"], guides=["cane-vs-palm-jaggery"],
  packs_title="For the bellam annam at your home",
  parts=[
   ("atreyapuram-p1", "dwkfHTgJ75w", "Paper from fire, by hand", "One quick press on a hot clay pot."),
   ("atreyapuram-p2", "jFH49pC-O7M", "Bellam or sugar, which came first?", "What the makers say, and a page from 1915."),
   ("atreyapuram-p3", "1ntnoTTG-Go", "How one village’s sweet travels", "From Vadapalli’s pilgrims to family abroad.")],
  text=[
   ("How are putharekulu made?", [
    "Putha means a coating and reku a sheet. In Atreyapuram (ఆత్రేయపురం), on the Godavari, the makers tell a legend: rice water once spilled onto a hot clay pot and dried into a sheet.",
    "They still work with a clay pot today, turned upside down over a fire of dry coconut leaves. A wet cloth is dipped in rice batter and pressed once on the pot. Steam rises. Seconds later three fingers lift the sheet free."]),
   ("Was it bellam or sugar first?", [
    "The makers say bellam came first. Sugar came later, and stayed. They still list rolls with bellam and pepper, bellam and cashew, and bellam and dry fruits.",
    "In 1915 the Godavari District Gazetteer wrote down how cane became bellam in this land: “The crop is cut in February with a bill-hook (pota katti) and made into jaggery the same day.” The juice was boiled “until it reaches such a consistency that it will no longer drip from the finger”."]),
   ("How did the sweet travel?", [
    "Pilgrims came to Venkanna at Vadapalli (వాడపల్లి), close to Atreyapuram, and carried putharekulu home. The boxes went over the Godavari at Rajahmundry, and then to family across the seas. Every box carries a village home."])],
  cook="Tonight: bellam annam. Cook the rice soft, stir in grated cheruku bellam and a spoon of ghee, and top it with cashews fried in ghee.",
  dish=("bellam annam", "paramannam"), spice="Jaggery", town="Atreyapuram",
  sources=[("F. R. Hemingway, Madras District Gazetteers: Godavari (1915 printing), pp. 73-74, 201 and 205", "https://archive.org/details/in.ernet.dli.2015.1427"),
   ("The Atreyapuram makers’ own description of the sweet, Government of India registry journal No. 170, pp. 47-52", None),
   ("The Hans India, 2016", None)]),

 dict(slug="jaggery", place="Anakapalli", te="బెల్లం · అనకాపల్లి",
  h1="Jaggery: Bellampatnam, and the word that sweetened English",
  title="Jaggery History: Anakapalli Bellam and the Word | 1acrefarms",
  desc="Anakapalli was once also called Bellampatnam, the jaggery town. And why English says jaggery: the word goes back to Sanskrit. Two short reels.",
  lede="Remember the bellam lump at home? That lump had a hometown, and its name went around the world.",
  buy="CBEL", packs=["CBEL"], recipes=["bellam-pongali", "chimmili", "bellam-atukulu"], guides=["cane-vs-palm-jaggery"],
  parts=[
   ("canejaggery-p1", "u9nhqubjKvE", "Bellampatnam, the jaggery town", "An old name of Anakapalli, on the Sarada river."),
   ("canejaggery-p2", "fgirIkaiDqE", "Why English says jaggery", "One Sanskrit word gave English two sweet ones.")],
  text=[
   ("Why was Anakapalli called Bellampatnam?", [
    "Anakapalli stands on the Sarada river. Among its old names the district’s own history page lists Bellampatnam (బెల్లంపట్నం): jaggery town.",
    "Its jaggery market was long called India’s second-biggest. The bellam left in lumps of about 15 kilos, most of it for Odisha, Chhattisgarh and West Bengal."]),
   ("Where does the word jaggery come from?", [
    "Jaggery is not an English word by birth. Hobson-Jobson, the old dictionary of Indian words in English, says it plainly in its 1903 edition: “jaggery is only another form of sugar”.",
    "Both words go back to the Sanskrit śarkarā (శర్కర). One branch travelled through the Malayalam chakkara and the Portuguese jagara and reached English as jaggery. The other became sugar. The same dictionary says śarkarā first meant grit or gravel."]),
   ("Why bellam at Sankranti?", [
    "On Bhogi morning there are muggulu at every door, the Gangireddu nods along, and the pongali pot boils over, sweet with dark bellam. In Andhra and Telangana homes bellam pongali belongs to Sankranti.",
    "At home we say bellam (బెల్లం). Cheruku bellam is made from sugarcane, and thati bellam from the sap of the palmyra palm. English uses the one word, jaggery, for both."])],
  cook="This Sankranti: bellam pongali, with dark pieces of cheruku bellam that melt straight into the pot.",
  dish=("bellam pongali", "bellam-pongali"), spice="Jaggery", town="Anakapalli", share="Send this story to someone",
  sources=[("Anakapalli district, history page (anakapalli.ap.gov.in)", None),
   ("The Hans India, 11 September 2017 (lump sizes and where they went)", None),
   ("H. Yule and A. C. Burnell, Hobson-Jobson, edited by W. Crooke (1903), pp. 446 and 862", "https://archive.org/details/hobsonjobsonbein00yuleuoft")]),

 dict(slug="chilli", place="Narasaraopet and Palnadu", te="మిరప · తేజ కారం",
  h1="How chilli came to India, and to Palnadu",
  title="History of Chilli in India: How It Reached Palnadu | 1acrefarms",
  desc="Chilli began in the Americas and reached Goa in the 1500s. Before it, the heat in the pot was pepper. The story up to Palnadu’s red fields, in three reels.",
  lede="The sizzle, the sneeze, the smile. The fire in Amma’s tadka crossed two oceans to get here.",
  buy="TEJA", packs=["TEJA", "SANN"], recipes=["kodi-vepudu", "vellulli-kaaram"], guides=["sannam-vs-teja-chilli", "chilli-powder-adulteration-test"],
  parts=[
   ("teja-p1", "idRq_Xufxb4", "How chilli reached Goa", "A plant from the Americas on Portuguese ships."),
   ("teja-p2", "J14tMbf1jvE", "A poet, a river and a 1795 map", "Before chilli, the heat was miriyalu."),
   ("teja-p3", "GtDwcCRNmxQ", "Palnadu’s red harvest", "Chillies across the bare rock at Grandhasiri.")],
  text=[
   ("Is chilli from India?", [
    "No. Chilli began in the Americas. In the 1500s Portuguese ships carried it across two oceans to Goa, where people called it “Pernambuco pepper”, a name that points to Brazil."]),
   ("What gave the heat before chilli?", [
    "Pepper did. Miriyalu (మిరియాలు), black pepper, was our first fire, and long pepper was used too. The food historian K. T. Achaya found no chilli in Indian writing before the sixteenth century.",
    "Then a poet sang of it. Purandara Dasa wrote a Kannada song about the new spice in the 1500s. A stone mantapa named for him still stands at Hampi."]),
   ("How did Palnadu turn red?", [
    "Palnadu had black soil, and the Krishna’s water beside it. A British map dated 1795 already marks this land as “Palnaud or Palnar”. Today about 4 in 10 of India’s chillies grow in Andhra Pradesh.",
    "At harvest the fields and the yards turn red. At Grandhasiri village the chillies are spread across the bare rock, as far as you can see. The pods lie in thin layers in the sun and are turned day after day. That drying takes about ten to fifteen days, and then the heaps go to market."])],
  cook="Tonight: kodi vepudu with Teja karam. It is extra hot, so a little goes a long way.",
  dish=("kodi vepudu", "kodi-vepudu"), spice="Chilli", share="Send this story to someone",
  sources=[("JSTOR Daily and Time (2007), on chilli’s journey to Goa", None),
   ("K. T. Achaya, as cited by YaleGlobal and Deccan Herald (pepper before chilli; Purandara Dasa’s song)", None),
   ("Map of Peninsular India, published by William Faden, London, 1795", P1 + "1800_Map_of_Peninsular_India-1795.jpg"),
   ("Spices Board of India, state-wise chilli production 2024-25", None),
   ("Spices Board of India, description of how the chilli is dried (2008)", None)]),

 dict(slug="sannam-and-palnadu", place="Narasaraopet and Palnadu", te="సన్నం · పల్నాటి యుద్ధం",
  h1="Sannam, Karempudi and the war of Palnadu",
  title="Sannam Meaning, Karempudi and Palnati Yuddham | 1acrefarms",
  desc="What sannam means, why Karempudi worships its heroes’ weapons every year, and who put Palnadu’s war into verse. Three short reels.",
  lede="A chilli named for its shape, from the land where the heroes’ weapons are still carried out in garlands.",
  buy="SANN", packs=["SANN"], recipes=["tomato-pachadi", "guddu-pulusu"], guides=["sannam-vs-teja-chilli"],
  parts=[
   ("sannam-p1", "fzjOf6-Etl4", "Why is it called sannam?", "The word simply means thin."),
   ("sannam-p2", "wUkjPyyHYN8", "Why Karempudi worships weapons", "A cockfight, two half-brothers and a river."),
   ("sannam-p3", "-HPMXrI1tHs", "Who put Palnadu’s war into verse?", "Srinatha of Kondaveedu, people say.")],
  text=[
   ("What does sannam mean?", [
    "Sannam (సన్నం) simply means thin. It is a long, slim pod, picked from December to May, dried for days in the sun and then sorted by colour and length. That was the chilli Ammamma asked for when the rolu came out."]),
   ("What is the festival at Karempudi?", [
    "Every year in Karempudi people carry out the weapons of Palnadu’s heroes, wrapped in red cloth and garlands, and worship them. The epic remembers why. It says it all began with a cockfight and ended with two half-brothers’ armies at war by the Naguleru river, about 800 years ago.",
    "The epic also remembers Brahmanaidu for chapa koodu (చాప కూడు): every caste seated together on one mat, for one meal. A British manual of 1883 already says that Karempudi “was the scene of the great cock-fights” in the ballads of the Palnad heroes. Historians find little hard evidence for the war beyond the ballads, so we tell it as the epic tells it."]),
   ("Who wrote the Palnati Veera Charitra?", [
    "It is popularly ascribed to Srinatha (శ్రీనాథుడు), the great Telugu poet of Kasikhandamu. That is not settled. What is known is that he served the court of Pedakomati Vema Reddy at Kondaveedu, the hill-fort capital of the Reddy kings. An artist who signed “W.R.” painted that fort on 19 February 1804, and its stone walls still stand on the bare rock."])],
  cook="Tonight: tomato pachadi with sannam karam. Medium heat, for every day.",
  dish=("tomato pachadi", "tomato-pachadi"), spice="Chilli", town="Karempudi",
  sources=[(KISTNA[0] + ", p. 161", KISTNA[1]),
   ("Spices Board of India, description of the sannam pod, harvest and drying (2008)", None),
   ("Deccan Chronicle, 2 December 2024 (the Karempudi festival)", None),
   ("ThePrint, 2023 (what is and is not known about the war)", None),
   ("Wikipedia: Srinatha (his years at the Kondaveedu court)", "https://en.wikipedia.org/wiki/Srinatha"),
   ("“Kondavid-drug near Guntur”, watercolour signed W.R., 19 February 1804, British Library", None)]),

 dict(slug="araku-hill-turmeric", place="Araku hills", te="కొండ పసుపు · అరకు",
  h1="Konda pasupu: hill turmeric and the road down from Araku",
  title="Konda Pasupu: Araku Turmeric, Ghat Road and Tunnels | 1acrefarms",
  desc="Turmeric in the Araku hill country in 1907, the ghat road to Anantagiri, and a railway with 58 tunnels. Two short reels.",
  lede="Remember Amma’s yellow fingertips? In 1907 turmeric was already written down as a crop of these hills.",
  buy="KPAS", packs=["KPAS"], recipes=["pasupu-annam", "pasupu-paalu"], guides=["hill-turmeric-vs-turmeric"],
  parts=[
   ("hillturmeric-p1", "7OmJwybGLLY", "1907: the hills’ own crop", "Niger, mustard and turmeric."),
   ("hillturmeric-p2", "RuS-nxs1m38", "Araku ghat road and 58 tunnels", "How the hills found a way out.")],
  text=[
   ("Did turmeric grow in the Araku hills?", [
    "In 1907 a British district record of Vizagapatam listed the crops of its hill country, then called the Agency: “Niger, mustard and turmeric.” So the crop was already at home up there.",
    "Getting it out was another matter. The same book says the harvest of the Aruku and Pádwa country “had no outlet”. The ways down were steep, and one of them, the book says, was not fit for carts."]),
   ("When was the Araku ghat road built?", [
    "In the 1880s a ghat road was cut up to Anantagiri. By the end of March 1887, says the same gazetteer, carts could get there."]),
   ("How many tunnels are on the Araku railway?", [
    "About eighty years after the road came a railway through the same hills. The Kothavalasa-Kirandul line, the KK line, opened in 1966-67 to carry iron ore to Visakhapatnam. It has 58 tunnels. If you ever took that train as a child, you shouted in every one of them.",
    "And konda pasupu (కొండ పసుపు) still does not hurry. It spends at least nine months in the ground. In March and April it is sold at the weekly shandies in the hills, and then it comes down to the plains and to your kitchen."])],
  cook="Tonight: golden pasupu annam with konda pasupu from the Araku and Maredumilli hills.",
  dish=("pasupu annam", "pasupu-annam"), spice="Turmeric", town="Araku",
  sources=[("W. Francis, Vizagapatam District Gazetteer (1907): the crops of the Agency", VIZAG + "122"),
   ("The same book: no outlet, and the tracks down", VIZAG + "157"),
   ("The same book: the ghat road to Anantagiri", VIZAG + "158"),
   ("Wikipedia: Kothavalasa-Kirandul line (opened 1966-67, 58 tunnels)", "https://en.wikipedia.org/wiki/Kothavalasa%E2%80%93Kirandul_line"),
   ("The Hans India, 17 April 2020 (nine months in the ground, and the weekly shandies)", "https://assets.thehansindia.com/andhra-pradesh/visakhapatnam-lack-of-market-for-turmeric-growers-cause-of-concern-617704")]),

 dict(slug="palm-jaggery-godavari", place="Godavari delta", te="తాటి బెల్లం · ముంజలు",
  h1="Thati bellam, munjalu and Arthur Cotton’s anicut",
  title="Thati Bellam, Munjalu and Arthur Cotton’s Anicut | 1acrefarms",
  desc="The climbers who scale 65-foot palmyras twice a day, and the engineer the Godavari delta still garlands. Two short reels.",
  lede="Remember summer munjalu? Someone climbed a palm for those. And the canal by your village has a story too.",
  buy="TBEL", packs=["TBEL"], recipes=["sunnundalu", "ragi-java", "palm-jaggery-coffee"], guides=["cane-vs-palm-jaggery"],
  parts=[
   ("palmjaggery-p1", "jfWn_kkQId4", "65 feet up a palmyra for munjalu", "The climb behind summer’s ice apples."),
   ("palmjaggery-p2", "K2pX_zLLg6k", "Arthur Cotton and the Dowleswaram anicut", "Why the delta garlands an engineer.")],
  text=[
   ("How is thati bellam made?", [
    "It starts with a climb. Near Visakhapatnam a palmyra can stand 65 feet high, and the climbers go up it twice a day. They come down with the palm’s sap and, in summer, with munjalu (ముంజలు), the ice apples.",
    "The palm’s sap, boiled down slowly, becomes thati bellam (తాటి బెల్లం). Behind every piece is someone’s climb."]),
   ("Who was Arthur Cotton?", [
    "In 1833 famine struck this coast so hard that people counted their age by it. “How old were you at the time of the Great Famine?” was still the way to ask, a British official wrote in 1878.",
    "Years later came an engineer, Captain Arthur Cotton. His family lived four miles from Rajahmundry in a hut of palmyra posts thatched with palmyra leaves. Their baby daughter died there and lies in a little graveyard looking down on the river."]),
   ("When was the Dowleswaram anicut built?", [
    "From 1847 thousands of hands built a stone anicut across the Godavari at Dowleswaram (ధవళేశ్వరం). Cotton fell ill with sunstroke, and one year the flood came nearly three weeks early. The works held. By 1852 the anicut was complete, and its canals carried the river to the fields.",
    "At 94 he was still writing letters to save India from famine. People across the delta still garland his statues, and the palmyras still stand tall."])],
  cook="Tonight: sunnundalu with palm bellam, or just a small piece stirred into your evening coffee.",
  dish=("sunnundalu", "sunnundalu"), spice="Jaggery", town="Dowleswaram",
  sources=[("People’s Archive of Rural India, 22 June 2020 (palm climbers near Visakhapatnam)", "https://ruralindiaonline.org/articles/munjalu"),
   ("H. Morris, A Descriptive and Historical Account of the Godavery District (1878), pp. 138 and 288", "https://archive.org/details/descriptivehisto00morrrich"),
   ("Lady Hope, General Sir Arthur Cotton: His Life and Work (1900), pp. 150-156 and 566-570", "https://archive.org/details/generalsirarthur01hope"),
   ("The Hans India, 2017 (Cotton’s statues across the delta)", None)]),

 dict(slug="cashew", place="Bapatla and Chirala coast", te="జీడిపప్పు · జీడి మామిడి",
  h1="Cashew: from Brazil to Amma’s payasam",
  title="Cashew Nut History: Brazil to Andhra, Jeedipappu | 1acrefarms",
  desc="How cashew trees sailed from Brazil to India in the 1500s, and what jeedi means in jeedipappu. Two short reels.",
  lede="Remember Amma’s cashew box, kept only for guests? You stole one anyway. That cashew had crossed an ocean.",
  buy="CASH", packs=["CASH"], recipes=["jeedipappu-pakodi", "kaju-upma"], guides=["cashew-grades-explained"],
  parts=[
   ("cashew-p1", "ASifD7D1n2o", "How cashew sailed from Brazil", "It came to hold the soil and stayed for the sweets."),
   ("cashew-p2", "oiCpin-VhH4", "What does jeedi mean?", "An old dictionary answers.")],
  text=[
   ("Where did cashew nuts come from?", [
    "Cashew trees are native to Brazil. Portuguese ships brought them to India in the 1500s, to Goa first, and they were planted to hold the soil of the coast.",
    "The trees spread along our coasts, all the way to Andhra. At Bapatla a cashew research station went on to breed its own trees, the BPP varieties. One of them, BPP-8, came out in 1993."]),
   ("Why do we say jeedipappu?", [
    "In C. P. Brown’s Telugu-English dictionary, in its 1903 edition, jeedi (జీడి) means “the sap or milk of the mango”. The cashew tree is jeedi mamidi (జీడి మామిడి), and pappu is the kernel inside.",
    "It is a strange fruit. The nut grows outside it, hanging below in a hard shell. Inside that shell is your jeedipappu."]),
   ("Who shelled cashews on this coast?", [
    "Around Vetapalem, on the Chirala coast, cashews have been shelled since at least the 1930s. It is patient work: the shell is hard, and the kernel has to come out whole.",
    "The trees came for the soil. The kernels stayed for our payasam, our laddus and our festival mornings, and for the child who hunts for the cashews first."])],
  cook="Tonight: jeedipappu pakodi with evening tea, or a handful roasted in ghee over payasam.",
  dish=("jeedipappu pakodi", "jeedipappu-pakodi"), spice="Cashew", share="Send this story to someone",
  sources=[("APEDA and the Directorate of Cashew Research, on how cashew came to India", None),
   ("Cashew Research Station, Bapatla: the BPP varieties", None),
   ("C. P. Brown, A Telugu-English Dictionary (1903)", "https://dsal.uchicago.edu/dictionaries/brown/"),
   ("The Hans India, 17 April 2018 (Vetapalem)", None)]),

 dict(slug="machilipatnam", place="Machilipatnam", te="మచిలీపట్నం · బందరు",
  h1="Machilipatnam: what filled the ships at Bandar?",
  title="Machilipatnam Port History: The Ships at Bandar | 1acrefarms",
  desc="Painted cloth, chay root red and turmeric in the holds: the old port of Machilipatnam, and how Narasaraopet was run from it until 1904. Two reels.",
  lede="Bandar, to us. A port of painted cloth where no ship sailed home half empty.",
  buy="TURM", packs=["TURM", "SANN", "TEJA"], recipes=["chepala-pulusu", "tomato-pachadi"], guides=["turmeric-adulteration-test"],
  parts=[
   ("machilipatnam-p1", "N_kn58c3Zyc", "What filled the ships at Bandar?", "A letter from January 1659 has the answer."),
   ("machilipatnam-p2", "3Frw8Ea_9I4", "Run from Machilipatnam until 1904", "Our town’s old district headquarters by the sea.")],
  text=[
   ("Why did ships come to Machilipatnam?", [
    "Machilipatnam (మచిలీపట్నం), Bandar to us, has been a port for centuries. Dutch traders arrived in 1605, and English ships soon followed.",
    "They came for cloth: cotton painted and dyed by hand in the Kistna and Godavari villages. The islands of the East wanted that cloth in exchange for their spices. Its deep red came from chay root (cherivelu), a small plant of the coastal sands."]),
   ("Did turmeric sail from Bandar?", [
    "Cloth was the cargo, but the holds were filled up. A letter from the East India Company, dated January 1659, said any vacant space in the returning ships was to be filled with rice, turmeric, gum-lac or cotton wool. The Kistna District Manual of 1883 also names turmeric among the old exports of Masulipatam."]),
   ("How was Narasaraopet tied to Machilipatnam?", [
    "Until 1904 our taluk sat in the old Kistna District, which was run from Machilipatnam. That year Narasaraopet, Guntur, Tenali, Sattenapalle, Palnad, Bapatla and Vinukonda were formed into a new Guntur District. Today Narasaraopet is the headquarters of Palnadu district.",
    "In those years the fields were already red. The 1883 Manual says chillies occupied “the astonishing extent” of 36,000 acres in the district. The map changed. The red stayed."])],
  cook="Tonight: chepala pulusu, fish in a tamarind gravy. Pasupu and salt go on the fish first, then the karam into the pot.",
  dish=("chepala pulusu", "chepala-pulusu"), spice="Turmeric", town="Machilipatnam",
  sources=[(KISTNA[0] + ", pp. 95 and 366", KISTNA[1]),
   ("Imperial Gazetteer of India, vol. XV (1908), pp. 319 and 329", "https://archive.org/details/imperialgazettee15grea"),
   ("W. Foster (ed.), The English Factories in India, p. 255 (the letter of January 1659)", "https://archive.org/details/englishfactories10fost")]),

 dict(slug="nellore", place="Nellore", te="నెల్లూరు · విక్రమ సింహపురి",
  h1="Nellore: Vikrama Simhapuri, Tikkana and chepala pulusu",
  title="Nellore History: Vikrama Simhapuri and Tikkana | 1acrefarms",
  desc="Nellore’s old name, the poet Tikkana, and how an 1873 manual puts fish from the Penna and chillies on one plate. Two short reels.",
  lede="Summer holidays meant the train to Ammamma’s house in Nellore. Ever asked what the town was called before?",
  buy="SANN", packs=["SANN", "TURM"], recipes=["chepala-pulusu", "tomato-pappu"], guides=["sannam-vs-teja-chilli"],
  parts=[
   ("nellore-p1", "7mQtqo1XnmE", "Vikrama Simhapuri, where Tikkana wrote", "Fifteen parvas of the Mahabharata, in Telugu."),
   ("nellore-p2", "mvFnXV6PHCw", "Nellore chepala pulusu", "The river gave the fish, the fields gave the fire.")],
  text=[
   ("What was Nellore called before?", [
    "Old records call it Vikrama Simhapuri (విక్రమ సింహపురి). The Indian Antiquary of 1909 writes “Vikramasimhapura (i. e., Nellore)”.",
    "Here, in the thirteenth century, the poet Tikkana Somayaji (తిక్కన సోమయాజి) put fifteen parvas of the Mahabharata into Telugu. He is the second poet of the Kavitrayam.",
    "In his day the heat in the pot came from black pepper. Chilli reached India with Portuguese traders only in the 1500s, so by the dates Tikkana’s Nellore cooked without it. That last step is our own reading, not a line from an old book."]),
   ("When did chilli reach Nellore’s plate?", [
    "Ask the Manual of the Nellore District, printed in 1873. It says the Penna has “many deep pools well-stocked with fish”, and that those fish “form a considerable portion of the diet of the people”. Further on it lists chillies in the fields, by their Telugu name, and counts them among the district’s chief exports.",
    "So by 1873 the river gave the fish and the fields gave the fire."]),
   ("What makes Nellore chepala pulusu different?", [
    "The sourness comes from tamarind and a piece of raw mango. It skips ginger and garlic, and it takes about three spoons of chilli powder for half a kilo of fish. Make it a day ahead, so the fish sits in the gravy overnight. Our own recipe is the wider Andhra way, with a little ginger-garlic."])],
  cook="This Sunday: chepala pulusu. Rub the fish with pasupu and salt, and give the gravy its red with sannam karam.",
  dish=("chepala pulusu", "chepala-pulusu"), spice="Chilli", town="Nellore",
  sources=[("J. A. C. Boswell, A Manual of the Nellore District (1873), pp. 2, 281 and 401", "https://archive.org/details/india.history.resource.476"),
   ("The Indian Antiquary, vol. 38 (1909), p. 88", "https://archive.org/details/in.ernet.dli.2015.207419"),
   ("SPS Nellore district website (Vikrama Simhapuri; Tikkana)", None),
   ("YaleGlobal (2004) and Time (2007), on chilli and Portuguese traders", None),
   ("Vismai Food, Nellore chepala pulusu (what goes in, and the overnight rest)", "https://vismaifood.com/en/nellore-chepala-pulusu-fish-curry-nellore-fish-curry-chapala-pulusu")]),

 dict(slug="uddanam-cashew", place="Uddanam and Palasa", te="ఉద్దానం · పలాస",
  h1="Uddanam and Palasa: the garden coast and its cashews",
  title="Uddanam, Baruva and Palasa Cashew: The Story | 1acrefarms",
  desc="Why Uddanam is called the garden, why steamers called at Baruva in 1882, and whose hands shell the cashews of Palasa. Three short reels.",
  lede="Andhra’s last stretch of shore before Odisha, where coconut, cashew and jackfruit grow side by side.",
  buy="CASH", packs=["CASH", "SANN"], recipes=["jeedipappu-pakodi", "kaju-upma"], guides=["cashew-grades-explained"],
  parts=[
   ("uddanam-palasa-p1", "Rss0gz24_QA", "Uddanam, the garden coast", "On a plain the sea left behind."),
   ("uddanam-palasa-p2", "AW9RMbFOAes", "Why boats came to Baruva in 1882", "Rice, coconuts, leaf platters and cashewnuts."),
   ("uddanam-palasa-p3", "nfTfb-OfG6Q", "Palasa, the cashew kernel town", "Most of the work is done by women, nut by nut.")],
  text=[
   ("Why do people call Uddanam the garden?", [
    "Uddanam (ఉద్దానం) is the coconut and cashew belt around Ichchapuram, Kaviti, Sompeta and Kanchili in Srikakulam district. The district’s census handbook of 2011 says the Kaviti belt is “popularly known as Udyanam or Udyanavanam”, the garden.",
    "The handbook also says this coastal plain was mainly formed by sea deposits. In 1882 the Ganjam District Manual noted that nowhere in the district except Uddanam did people raise a second crop. A garden the sea made, and people kept."]),
   ("Why did steamers stop at Baruva?", [
    "Baruva is a quiet beach today. The 1882 Manual says British India steamers to and from Rangoon called there once a fortnight. Every winter “native vessels” came from Madras to take rice, cashewnuts, coconuts and leaf platters. So cashew was leaving this coast by sea more than 140 years ago."]),
   ("Who shells the cashews of Palasa?", [
    "Palasa (పలాస) is Andhra Pradesh’s biggest cashew kernel centre. Most of the shelling, peeling, sorting and grading is done by women, nut by nut.",
    "On 11 October 2018 Cyclone Titli crossed this coast and brought down cashew and coconut trees across Uddanam. Farmers replanted, row by row. Every whole kernel is someone’s patient work."])],
  cook="Tonight: jeedipappu pakodi. Toss whole cashews in besan with a spoon of sannam karam, salt and curry leaves, and fry them golden.",
  dish=("jeedipappu pakodi", "jeedipappu-pakodi"), spice="Cashew", town="Palasa",
  sources=[("T. J. Maltby, The Ganjam District Manual (1882), pp. 232 and 290", "https://archive.org/details/wbsl.15602"),
   ("District Census Handbook, Srikakulam (2011), pp. 24 and 152", None),
   ("Srikakulam district website, 2019 (Palasa)", None),
   ("News reports on Cyclone Titli, October 2018, and the replanting", None)]),
]
