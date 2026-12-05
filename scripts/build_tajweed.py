#!/usr/bin/env python3
"""Génère les leçons de تجويد (شرح المقدمة الجزرية) — une leçon par بيت."""
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/الدقائق المحكمة في شرح المقدمة الجزرية في التجويد__6548ff67_ocr_deepseek.md')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'jazariyya'
OUT.mkdir(parents=True, exist_ok=True)

# ─── versets (أبيات) de la المقدمة الجزرية ────────────────────────────────
VERSES = [
    "يَقُولُ رَاجِي عَفْوِ رَبِّ سَامِعِ مُحَمَّدُ بْنُ الجَزَرِيِّ الشَّافِعِي",
    "الْحَمْدُ لِلهِ وَصَلَّى اللهُ عَلَى نَبِيِّهِ وَمُصْطَفَاهُ",
    "مُحَمَّدٍ وَآلِهِ وَصَحْبِهِ وَمُقْرِئِ الْقُرْآنِ مَعَ مُحِبِّهِ",
    "وَبَعْدُ إِنَّ هَذِهِ مُقَدِّمَةٌ فِيمَا عَلَى قَارِئِهِ أَنْ يَعْلَمَهُ",
    "إِذْ وَاجِبٌ عَلَيْهِمْ مُحَتَّمٌ قَبْلَ الشُّرُوعِ أَوَّلًا أَنْ يَعْلَمُوا",
    "مَخَارِجَ الْحُرُوفِ وَالصِّفَاتِ لِيَنْطِقُوا بِأَفْصَحِ اللُّغَاتِ",
    "مُحَرِّرِي التَّجْوِيدِ وَالمَوَاقِفِ وَمَا الَّذِي رُسِمَ فِي المَصَاحِفِ",
    "مِنْ كُلِّ مَقْطُوعٍ وَمَوْصُولٍ بِهَا وَتَاءِ أُنْثَى لَمْ تُكْتَبْ بِهَا",
    "مَخَارِجُ الْحُرُوفِ سَبْعَةَ عَشَرَ عَلَى الَّذِي يَخْتَارُهُ مَنِ اخْتَبَرْ",
    "لِلْجَوْفِ أَلِفٌ وَأُخْتَاهَا وَهِيَ حُرُوفُ مَدٍّ لِلْهَوَاءِ تَنْتَهِي",
    "ثُمَّ لِأَقْصَى الْحَلْقِ هَمْزٌ هَاءُ ثُمَّ لِوَسْطِهِ فَعَيْنٌ حَاءُ",
    "أَدْنَاهُ غَيْنٌ خَاؤُهَا وَالْقَافُ أَقْصَى اللِّسَانِ فَوْقُ ثُمَّ الْكَافُ",
    "أَسْفَلُ وَالْوَسْطُ فَجِيمُ الشِّينُ يَا وَالضَّادُ مِنْ حَافَتِهِ إِذْ وَلِيَا",
    "لِأَضْرَاسِ مِنْ أَيْسَرَ أَوْ يُمْنَاهَا وَاللَّامُ أَدْنَاهَا لِمُنْتَهَاهَا",
    "وَالنُّونُ مِن طَرَفِهِ تَحْتُ اجْعَلُوا وَالرَّا يُدَانِيهِ لِظَهْرٍ أَدْخَلُ",
    "وَالطَّاءُ وَالدَّالُ وَتَا مِنْهُ وَمِنْ عُلْيَا الثَّنَايَا وَالصَّفِيرُ مُسْتَكِنْ",
    "مِنْهُ وَمِنْ فَوْقِ الثَّنَايَا السُّفْلَى وَالظَّاءُ وَالدَّالُ وَتَا لِلْعُلْيَا",
    "مِنْ طَرَفَيْهِمَا وَمِنْ بَطْنِ الشَّفَةِ فَالْفَا مَعَ اطْرَافِ الثَّنَايَا الْمُشْرِفَةِ",
    "لِلشَّفَتَيْنِ الْوَاوُ بَاءٌ مِيمُ وَغُنَّةٌ مَخْرَجُهَا الْخَيْشُومُ",
    "صِفَاتُهَا جَهْرٌ وَرِخْوٌ مُسْتَفِلْ مُنْفَتِحٌ مُصْمَتَةٌ وَالضَّدَّ قُلْ",
    "مَهْمُوسُهَا فَحَثَّهُ شَخْصٌ سَكَتَ شَدِيدُهَا لَفْظُ أَجِدْ قَطٍ بَكَتْ",
    "وَبَيْنَ رِخْوٍ وَالشَّدِيدِ لِنْ عُمَرْ وَسَبْعَ عُلُوٍ خُصَّ ضَغْطٍ قِظْ حَصَرْ",
    "وَصَادُ ضَادُ طَاءُ ظَاءُ مُطْبَقَةْ وَفَرَّ مِنْ لُبِّ الْحُرُوفُ الْمُذْلَقَةْ",
    "صَفِيرُهَا صَادٌ وَزَايٌ سِينُ قَلْقَلَةٌ قُطْبُ جَدٍّ وَاللَّيِّنُ",
    "وَاوٌ وَيَاءٌ سُكِّنَا وَانْفَتَحَا قَبْلَهُمَا وَالانْحِرَافُ صُحِّحَا",
    "فِي اللَّامِ وَالرَّا وَبِتَكْرِيرٍ جُعِلْ وَلِتَفَشِّي الشِّينُ ضَادًا اسْتَطِلْ",
    "وَالْأَخْذُ بِالتَّجْوِيدِ حَتْمٌ لَازِمُ مَنْ لَمْ يُصَحِّحِ الْقُرْآنَ آثِمُ",
    "لِأَنَّهُ بِهِ الْإِلَهُ أَنْزَلَا وَهَكَذَا مِنْهُ إِلَيْنَا وَصَلَا",
    "وَهُوَ أَيْضًا حِلْيَةُ التِّلَاوَةِ وَزِينَةُ الْأَدَاءِ وَالْقِرَاءَةِ",
    "وَهُوَ إِعْطَاءُ الْحُرُوفِ حَقَّهَا مِنْ كُلِّ صِفَةٍ وَمُسْتَحَقَّهَا",
    "وَرَدُّ كُلِّ وَاحِدٍ لِأَصْلِهِ وَاللَّفْظُ فِي نَظِيرِهِ كَمِثْلِهِ",
    "مُكَمَّلًا مِنْ غَيْرِ مَا تَكَلُّفٍ بِاللُّطْفِ فِي النُّطْقِ بِلَا تَعَسُّفِ",
    "وَلَيْسَ بَيْنَهُ وَبَيْنَ تَرْكِهِ إِلَّا رِيَاضَةُ امْرِئٍ بِفَكِّهِ",
    "فَرَقِّقَنْ مُسْتَفِلًا مِنْ أَحْرُفِ وَحَاذِرَنْ تَفْخِيمَ لَفْظِ الأَلِفِ",
    "وَهَمْزَ الْحَمْدُ أَعُوذُ إِهْدِنَا اللَّهُ ثُمَّ لَامَ لِلَّهِ لَنَا",
    "وَلْيَتَلَطَّفْ وَعَلَى اللَّهِ وَلَا الضُّرْ وَالْمِيمَ مِنْ مَخْمَصَةٍ وَمِن مَّرَضْ",
    "وَبَاءَ بَرْقٍ بَاطِلٍ بِهِمْ بِذِي وَاحْرِصْ عَلَى الشِّدَّةِ وَالْجَهْرِ الَّذِي",
    "فِيهَا وَفِي الْجِيمِ كَحُبِّ الصَّبْرِ رَبْوَةٍ أُجْتُثَّتْ وَحَجِّ الْفَجْرِ",
    "وَبَيِّنَنْ مُقَلْقِلًا إِنْ سَكَنَا وَإِنْ يَكُنْ فِي الْوَقْفِ كَانَ أَبْيَنَا",
    "وَحَاءَ حَصْحَصَ أَحَطْتُ الْحَقُّ وَسِينَ مُسْتَقِيمٍ يَسْطُو يَسْقُو",
    "وَرَقِّقِ الرَّاءَ إِذَا مَا كُسِرَتْ كَذَاكَ بَعْدَ الْكَسْرِ حَيْثُ سَكَنَتْ",
    "إِنْ لَمْ تَكُنْ مِنْ قَبْلِ حَرْفِ اسْتِعْلَاءٍ أَوْ كَانَتِ الْكَسْرَةُ لَيْسَتْ أَصْلًا",
    "وَالْخُلْفُ فِي فَرْقٍ لِكَسْرٍ يُوجَدُ وَأَخْفِ تَكْرِيرًا إِذَا تُشَدَّدُ",
    "وَفَخِّمِ اللَّامَ مِنِ اسْمِ اللَّهِ عَنْ فَتْحٍ أَوْ ضَمٍّ كَعَبْدِ اللَّهِ",
    "وَحَرْفَ الِاسْتِعْلَاءِ فَخِّمْ وَاخْصُصَا لِاطْبَاقِ أَقْوَى نَحْوُ قَالَ وَالْعَصَا",
    "وَبَيِّنِ الْإِطْبَاقَ مِنْ أَحَطْتُ مَعَ بَسَطْتَ وَالْخُلْفُ بِنَخْلُقْكُمْ وَقَعْ",
    "وَاحْرِصْ عَلَى السُّكُونِ فِي جَعَلْنَا أَنْعَمْتَ وَالْمَغْضُوبِ مَعَ ضَلَلْنَا",
    "وَخَلِّصِ انْفِتَاحَ مَحْذُورًا عَسَى خَوْفَ اشْتِبَاهِهِ بِمَحْظُورًا عَصَى",
    "وَرَاعِ شِدَّةً بِكَافٍ وَبَتَّا كَشِرْكِكُمْ وَتَتَوَفَّى فِتْنَتَنَا",
    "وَأَوَّلِي مِثْلِ وَجِنْسٍ إِنْ سَكَنْ أَدْغِمْ كَقُلْ رَبِّ وَبَلْ لَا وَأَبِنْ",
    "فِي يَوْمٍ مَعَ قَالُوا وَهُمْ وَقُلْ نَعَمْ سَبْحَةً لَا تُزِغْ قُلُوبُ فَالْقَمَرْ",
    "وَالضَّادَ بِاسْتِطَالَةٍ وَمَخْرَجِ مَيَّزْ مِنَ الظَّاءِ وَكُلُّهَا تَجِي",
    "فِي الظَّعْنِ ظِلُّ الظُّهْرِ عُظْمُ الْحِفْظِ أَيْقِظْ وَأَنْظِرْ عَظْمَ ظَهْرِ اللَّفْظِ",
    "ظَاهِرْ لَظَى شُوَاظُ كَظَمَ ظَلَمَا أَغْلَظْ ظَلَامَ ظُفُرِ انْتَظِرْ ظَمَا",
    "أَظْفَرَ ظَنًّا كَيْفَ جَا وَعِظْ سِوَى عَضِينَ ظَلَّ النَّحْلِ زُخْرُفٍ سَوَا",
    "وَظَلَّتْ ظَلُومٌ وَبِرُومٌ ظَلُّوا كَالْحِجْرِ ظَلَّتْ شُعَرَاءُ نَظَلُّ",
    "يَظْلَلْنَ مَحْظُورًا مَعَ الْمُحْتَظِرِ وَكُنْتَ فَظًّا وَجَمِيعِ النَّظَرِ",
    "إِلَّا بِوَيْلٍ هَلْ وَأُولَى نَاضِرَةِ وَالْغَيْظِ لَا الرَّعْدِ وَهُودٍ قَاصِرَةِ",
    "وَالْحَظْ لَا الْحَضِّ عَلَى الطَّعَامِ وَفِي ضَنِينِ الْخِلَافُ سَامِي",
    "وَإِنْ تَلَاقَيَا الْبَيَانُ لَازِمُ أَنْقَضَ ظَهْرَكَ يَعَضُّ الظَّالِمُ",
    "وَاضْطُرَّ مَعَ وَعَظْتَ مَعَ أَفَضْتُمْ وَصَفَّ هَا جِبَاهُهُمْ عَلَيْهِمُ",
    "وَأَظْهِرِ الْغُنَّةَ مِنْ نُونٍ وَمِنْ مِيمٍ إِذَا مَا شُدِّدَا وَأَخْفِيَنْ",
    "الْمِيمَ إِنْ تَسْكُنْ بِغُنَّةٍ لَدَى بَاءٍ عَلَى الْمُخْتَارِ مِنْ أَهْلِ الْأَدَا",
    "وَأَظْهِرَنْهَا عِنْدَ بَاقِي الْأَحْرُفِ وَاحْذَرْ لَدَى وَاوٍ وَفَا أَنْ تَخْتَفِي",
    "وَحُكْمُ تَنْوِينٍ وَنُونٍ يُلْفَى إِظْهَارٌ أَدْغَامٌ وَقَلْبٌ اخْفَا",
    "فَعِنْدَ حَرْفِ الْحَلْقِ أَظْهِرْ وَادْغِمْ فِي اللَّامِ وَالرَّا لَا بِغُنَّةٍ لَزِمْ",
    "وَأَدْغِمَنْ بِغُنَّةٍ فِي يُومِنُ إِلَّا بِكَلِمَةٍ كَدُنْيَا صِنْوَانُ",
    "وَالْقَلْبُ عِنْدَ الْبَا بِغُنَّةٍ كَذَا الْإِخْفَا لَدَى بَاقِي الْحُرُوفِ أُخِذَا",
    "وَالْمَدُّ لَازِمٌ وَوَاجِبٌ أَتَى وَجَائِزٌ وَهُوَ وَقَصْرٌ ثَبَتَا",
    "فَلَازِمٌ إِنْ جَاءَ بَعْدَ حَرْفِ مَدّ سَاكِنٌ حَالَيْنِ وَبِالطُّولِ يُمَدْ",
    "وَوَاجِبٌ إِنْ جَاءَ قَبْلَ هَمْزَةِ مُتَّصِلًا إِنْ جُمِعَا بِكِلْمَةِ",
    "وَجَائِزٌ إِذَا أَتَى مُنْفَصِلًا أَوْ عَرَضَ السُّكُونُ وَقْفًا مُسْجَلًا",
    "وَبَعْدَ تَجْوِيدِكَ لِلْحُرُوفِ لَا بُدَّ مِنْ مَعْرِفَةِ الْوُقُوفِ",
    "وَالِابْتِدَاءِ وَهِيَ تُقْسَمُ إِذَنْ ثَلَاثَةً تَامٌّ وَكَافٍ وَحَسَنْ",
    "وَهِيَ لِمَا تَمَّ فَإِنْ لَمْ يُوجَدِ تَعَلُّقٌ أَوْ كَانَ مَعْنًى فَابْتَدِي",
    "فَالتَّامُ فَالْكَافِي وَلَفْظًا فَامْنَعَنْ إِلَّا رُؤُوسَ الْآيِ جَوَّزْ فَالْحَسَنْ",
    "وَغَيْرُ مَا تَمَّ قَبِيحٌ وَلَهُ الْوَقْفُ مُضْطَرًّا وَيَبْدَا قَبْلَهُ",
    "وَلَيْسَ فِي الْقُرْآنِ مِنْ وَقْفٍ وَجَبْ وَلَا حَرَامٌ غَيْرَ مَا لَهُ سَبَبْ",
    "وَاعْرِفْ لِمَقْطُوعٍ وَمَوْصُولٍ وَتَا فِي مُصْحَفِ الْإِمَامِ فِيمَا قَدْ أَتَى",
    "فَاقْطَعْ بِعَشْرِ كَلِمَاتٍ أَنْ لَا مَعَ مَلْجَإٍ وَلَا إِلَهَ إِلَّا",
    "وَتَعْبُدُوا يَاسِينَ ثَانِي هُودَ لَا يُشْرِكْنَ تُشْرِكْ يَدْخُلْنَ تَعْلُوا عَلَى",
    "أَنْ لَا يَقُولُوا لَا أَقُولَ إِنْ مَا بِالرَّعْدِ وَالْمَفْتُوحَ صِلْ وَعَنْ مَا",
    "نَهَوْا اقْطَعُوا مِنْ مَا بِرُومِ وَالنِّسَا خُلْفُ الْمُنَافِقِينَ أَمْ مَنْ أَسَّسَا",
    "إِنْ مَا كَسَرَ الْمَفْتُوحَ لَمَّ وَأَنْ حَيْثُ مَا وَذِبِحَ فَضَّلَتِ النِّسَا",
    "لِأَنْعَامِ وَالْمَفْتُوحَ يَدْعُونَ مَعَا وَخُلْفُ الْأَنْفَالِ وَنَحْلِ وَقَعَا",
    "وَكُلُّ مَا سَأَلْتُمُوهُ وَاخْتَلَفْ رُدُّوا كَذَا قُلْ بِسْمِ مَا وَالْوَصْلَ صِفْ",
    "خَلَفْتُمُونِي وَاشْتَرَوْا فِي مَا أَقْطَعَا أُوحِي أَفَضْتُمْ اشْتَهَتْ يَبْلُو مَعَا",
    "ثَانِي فَعَلْنَ وَقَعَتْ رُومٌ كِلَا تَنْزِيلُ شُعَرَا وَغَيْرَ ذِي صِلَا",
    "فَأَيْنَمَا كَالنَّحْلِ صِلْ وَمُخْتَلِفْ فِي الشُّعَرَا الْأَحْزَابِ وَالنِّسَا وَصِفْ",
    "وَصِلْ فَإِلَمْ هُودَ أَلَّنْ نَجْعَلَ نَجْمَعَ كَيْلَا تَحْزَنُوا تَأْسَوْا عَلَى",
    "حَجٌّ عَلَيْكَ خَرَجَ وَقَطَعْهُمْ عَنْ مَنْ يَشَاءُ مَنْ تَوَلَّى يَوْمَ هُمْ",
    "وَمَالِ هَذَا وَالَّذِينَ هَؤُلَا تَحِينَ فِي الْإِمَامِ صِلْ وَوَهَّلَا",
    "وَوَزَنُوهُمْ وَكَالُوهُمْ صِلِ كَذَا مِنْ آلِ وَهَا وَيَا لَا تَفْصِلِ",
    "وَرَحْمَةُ الزُّخْرُفِ بِالتَّاءِ زَبَرَهُ الْأَعْرَافِ رُومِ هُودِ كَافِ الْبَقَرَةِ",
    "نِعْمَتُهَا ثَلَاثُ نَحِلٍ إِبْرَهُمْ مَعًا أَخِيرَاتُ عُقُودَ الثَّانِ هُمْ",
    "لُقْمَانُ ثُمَّ فَاطِرٌ وَالطُّورِ عِمْرَانُ لَعْنَتْ بِهَا وَالنُّورِ",
    "وَامْرَأَتْ يُوسُفَ عِمْرَانَ الْقَصَصْ تَحْرِيمُ مَعْصِيَتْ بِقَدْ سَمِعْ يُخَصّ",
    "شَجَرَتِ الدُّخَانِ سُنَّتْ فَاطِرْ كُلًّا وَالْأَنْفَالِ وَحَرْفِ غَافِرْ",
    "قُرَّتْ عَيْنٍ جَنَّتْ فِي وَقَعَتْ فِطْرَتْ بَقِيَّتْ وَابْنَتْ وَكَلِمَتْ",
    "أَوْسَطَ الْأَعْرَافِ وَكُلُّ مَا اخْتَلَفَ جَمْعًا وَفَرْدًا فِيهِ بِالتَّاءِ عُرِفْ",
    "وَابْدَأْ بِهَمْزِ الْوَصْلِ مِنْ فِعْلٍ بِضَمّْ إِنْ كَانَ ثَالِثٌ مِنَ الْفِعْلِ يُضَمّْ",
    "وَاكْسِرْهُ حَالَ الْكَسْرِ وَالْفَتْحِ وَفِي الْأَسْمَاءِ غَيْرَ اللَّامِ كَسْرُهَا وَفِي",
    "ابْنٍ مَعَ ابْنَةِ امْرِئٍ وَاثْنَيْنِ وَامْرَأَةٍ وَاسْمٍ مَعَ اثْنَتَيْنِ",
    "وَحَاذِرِ الْوَقْفَ بِكُلِّ الْحَرَكَةْ إِلَّا إِذَا رُمْتَ فَبَعْضُ حَرَكَةْ",
    "إِلَّا بِفَتْحٍ أَوْ بِنَصْبٍ وَأَشِمْ إِشَارَةً بِالضَّمِّ فِي رَفْعٍ وَضَمّْ",
    "وَقَدْ تَقَضَّى نَظْمِيَ الْمُقَدِّمَهْ مِنِّي لِقَارِئِ الْقُرْآنِ تَقْدِمَهْ",
    "وَالْحَمْدُ لِلَّهِ لَهَا خِتَامُ ثُمَّ الصَّلَاةُ بَعْدُ وَالسَّلَامُ",
    "عَلَى النَّبِيِّ الْمُصْطَفَى الْمُخْتَارِ وَآلِهِ وَصَحْبِهِ الْأَطْهَارِ",
]

# ─── sections (أبواب) : (titre, index de début, index de fin exclusif) ─────
SECTIONS = [
    ("المقدمة", 0, 8),
    ("مخارج الحروف", 8, 25),
    ("صفات الحروف", 25, 32),
    ("باب التجويد", 32, 39),
    ("باب الترقيق", 39, 46),
    ("باب الراءات", 46, 49),
    ("باب اللامات", 49, 51),
    ("باب الضاد والظاء", 51, 58),
    ("التحذيرات", 58, 61),
    ("النون والميم المشددتان والميم الساكنة", 61, 64),
    ("النون الساكنة والتنوين", 64, 68),
    ("المد والقصر", 68, 72),
    ("الوقف والابتداء", 72, 78),
    ("المقطوع والموصول", 78, 93),
    ("باب التاءات", 93, 100),
    ("باب همزة الوصل", 100, 103),
    ("باب الوقف على أواخر الكلم", 103, 105),
    ("الخاتمة", 105, 108),
]

# ─── lecture + extraction du شرح par vers ─────────────────────────────────
def norm(s):
    s = re.sub(r'[\u064b-\u065f\u0670\u06d6-\u06ed]', '', s)
    s = re.sub(r'[٠-٩0-9]', '', s)
    return re.sub(r'[\s*#ـ\[\]()«»،.\u06dd\u06de۝]+', '', s)


# diacritiques (harakat/tachkeel) à retirer de l'affichage du matn
DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)

lines = SRC.read_text(encoding='utf-8').splitlines()
poem_start = 0
for i, ln in enumerate(lines):
    if 'يَقُولُ رَاجِي' in ln:
        poem_start = i
        break

def first_words(verse, n=3):
    ws = verse.split()[:n]
    return ' '.join(ws)

def find_sharh_start(verse):
    """Trouve le début du شرح : la ligne où le premier mot du vers est cité entre parenthèses."""
    fw = norm(verse.split()[0])
    for i in range(poem_start, len(lines)):
        s = lines[i].strip()
        if s.startswith('(') and norm(s[1:]).startswith(fw):
            return i
    return None

def clean_para(block):
    out = []
    for raw in block:
        s = re.sub(r'<[^>]+>', '', raw).strip()
        s = s.strip('*').strip()
        if not s:
            continue
        if re.fullmatch(r'[٠-٩0-9]{1,3}', s):
            continue
        if re.fullmatch(r'-{3,}', s):
            continue
        if re.fullmatch(r'\*{2,}', s):
            continue
        if re.match(r'^\([٠-٩0-9]+\)', s):
            continue
        out.append(s)
    return ' '.join(out)

starts = [find_sharh_start(v) for v in VERSES]

lessons = []
for idx, verse in enumerate(VERSES):
    bab = next((t for t, s, e in SECTIONS if s <= idx < e), '')
    pos = starts[idx]
    nxt = starts[idx + 1] if idx + 1 < len(VERSES) else None
    if pos is None:
        sharh = ''
    else:
        # le شرح va de pos jusqu'au début du شرح suivant
        end = nxt if nxt else pos + 60
        sharh = clean_para(lines[pos:end])
    lessons.append({'num': idx + 1, 'verse': verse, 'bab': bab, 'sharh': sharh})

print(f'{len(lessons)} leçons')
empty = sum(1 for L in lessons if not L['sharh'].strip())
print(f'leçons sans شرح : {empty}')

# ─── HTML ─────────────────────────────────────────────────────────────────
def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

SHEIKH = 'الشيخ زكريا الأنصاري — شرح المقدمة الجزرية'
MATN_AUTHOR = 'الإمام ابن الجزري'

CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52; --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
      * { box-sizing:border-box; }
      body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%, #f3ead5 0%, var(--cream) 46%); color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2.1; overflow-x:hidden; }
      .frame { max-width:780px; margin:0 auto; padding:2rem 1.25rem 4rem; }
      nav.top { display:flex; justify-content:space-between; align-items:center; gap:.75rem; padding-bottom:.8rem; border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
      nav.top a:hover { color:var(--gold); }
      header { text-align:center; margin-bottom:1.6rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.9; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap; padding:.6rem .8rem; margin-bottom:1rem; border:1px solid #e5e0d4; border-radius:10px; background:#fff; }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none; background:var(--green); color:#fff; border-radius:8px; }
      .vnav a.disabled { opacity:.4; pointer-events:none; }
      article { font-size:1.08rem; text-align:justify; }
      .matn { margin:1rem 0; padding:1rem 1.2rem; background:#eef3fd; border:1px solid #c6d5f0; border-radius:10px; font-weight:600; color:#1d4ed8; font-size:1.15rem; text-align:center; }
      .sharh { color:#44403c; }
      .sharh p { margin:.5rem 0; }
      .section-title { margin:1.6rem 0 .8rem; font-size:1.15rem; font-weight:600; color:var(--gold); }
      .topics { display:grid; grid-template-columns:1fr; gap:.5rem; }
      .card { display:flex; gap:.7rem; align-items:center; background:var(--card); border:1px solid var(--border); border-radius:12px; padding:.6rem .9rem; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .dot { flex:0 0 auto; width:1.8rem; height:1.8rem; display:flex; align-items:center; justify-content:center; border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; }
      .card .label { font-weight:600; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""

def lesson_page(d, prev, nxt, all_lessons):
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    sharh_html = '\n'.join(f'<p>{H.escape(p)}</p>' for p in d['sharh'].split('  ') if p.strip()) if d['sharh'] else '<p class="empty">(لا يوجد شرح مستخرج لهذا البيت)</p>'
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>البيت {ar(d["num"])} — {SHEIKH}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="/">→ الرئيسية</a>
        <a href="/tajweed">↑ التجويد</a>
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:90px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(d["verse"])}</h1>
        <p class="sub">{H.escape(d["bab"])} — {MATN_AUTHOR}</p>
      </header>
      <div class="vnav">{prev_html}<a href="/jazariyya/">↑ المقدمة الجزرية</a>{next_html}</div>
      <article>
        <div class="matn">{H.escape(strip_tashkeel(d["verse"]))}</div>
        <div class="sharh">{sharh_html}</div>
      </article>
      <div class="vnav" style="position:static;">{prev_html}<a href="/jazariyya/">↑ المقدمة الجزرية</a>{next_html}</div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''

def category_page(all_lessons):
    groups = []
    for d in all_lessons:
        if not groups or groups[-1][0] != d['bab']:
            groups.append([d['bab'], [d]])
        else:
            groups[-1][1].append(d)
    parts = []
    for bab, lst in groups:
        cards = '\n'.join(
            f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
            f'<span class="label">{H.escape(x["verse"])}</span></a>'
            for x in lst)
        parts.append(f'<div class="section-title">{H.escape(bab)} ({len(lst)})</div>\n<div class="topics">\n{cards}\n</div>')
    body = '\n'.join(parts)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>المقدمة الجزرية في التجويد — {MATN_AUTHOR}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  </head>
  <body>
    <div class="frame">
      <nav class="top"><a href="/">→ الرئيسية</a></nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>المقدمة الجزرية في التجويد</h1>
        <p class="sub">{SHEIKH}</p>
      </header>
      {body}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''

import glob as _glob
for _f in _glob.glob(str(OUT / '[0-9]*.html')):
    Path(_f).unlink()
for i, d in enumerate(lessons):
    prev = lessons[i - 1] if i > 0 else None
    nxt = lessons[i + 1] if i < len(lessons) - 1 else None
    (OUT / f'{d["num"]}.html').write_text(lesson_page(d, prev, nxt, lessons), encoding='utf-8')
(OUT / 'index.html').write_text(category_page(lessons), encoding='utf-8')
print(f'{len(lessons)} leçons écrites dans {OUT}')
