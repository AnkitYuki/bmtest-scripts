import json
import uuid

# Base high-density technical domains to rotate through the 300 entries
domains = [
    {"en": "Quantum Cryptography & Key Distribution Systems", "fr": "Systèmes de Cryptographie Quantique et de Distribution de Clés", "hi": "क्वांटम क्रिप्टोग्राफी और कुंजी वितरण प्रणाली", "mr": "क्वांटम क्रिप्टोग्राफी आणि की वितरण प्रणाली", "es": "Sistemas de Criptografía Cuántica y Distribución de Claves"},
    {"en": "CRISPR-Cas9 Genetic Architectural Sequencing", "fr": "Séquençage Architectural Génétique CRISPR-Cas9", "hi": "क्रिस्पर-कैस9 जेनेटिक आर्किटेक्चरल अनुक्रमण", "mr": "क्रिस्पर-कॅस९ जेनेटिक आर्किटेक्चरल सिक्वेन्सिंग", "es": "Secuenciación Arquitectónica Genética CRISPR-Cas9"},
    {"en": "High-Frequency Algorithmic Market Trading Infrastructure", "fr": "Infrastructure de Trading de Marché Algorithmique à Haute Fréquence", "hi": "हाई-फ्रीक्वेंसी एल्गोरिद्मिक Market ट्रेडिंग इंफ्रास्ट्रक्चर", "mr": "हाय-फ्रीक्वेंसी अल्गोरिदम मार्केट ट्रेडिंग इन्फ्रास्ट्रक्चर", "es": "Infraestructura de Negociación de Mercado Algorítmica de Alta Frecuencia"},
    {"en": "Autonomous Vehicle Convolutional Vision & Object Detection", "fr": "Vision Convolutionnelle et Détection d'Objets pour Véhicules Autonomes", "hi": "स्वायत्त वाहन कनवोल्यूशनल विज़न और ऑब्जेक्ट डिटेक्शन", "mr": "स्वायत्त वाहन कॉन्व्होल्युशनल व्हिजन आणि ऑब्जेक्ट डिटेक्शन", "es": "Visión Convolucional y Detección de Objetos para Vehículos Autónomos"},
    {"en": "Distributed Ledger Byzantine Fault Tolerance Protocols", "fr": "Protocoles de Tolérance aux Pannes Byzantines des Registres Distribués", "hi": "वितरित बहीखाता बायज़ेंटाइन दोष सहिष्णुता प्रोटोकॉल", "mr": "वितरित लेजर बायझँटाईन फॉल्ट टॉलरन्स प्रोटोकॉल", "es": "Protocolos de Tolerancia a Fallas Bizantinas de Libro Mayor Distribuido"},
    {"en": "Transformer-Based Neural Architecture & Attention Layer Scaling", "fr": "Architecture Neuronale Basée sur les Transformers et Mise à l'Échelle des Couches d'Attention", "hi": "ट्रांसफार्मर-आधारित न्यूरल आर्किटेक्चर और अटेंशन लेयर स्केलिंग", "mr": "ट्रान्सफॉर्मर-आधारित न्यूरल आर्किटेक्चर आणि अटेंशन लेयर स्केलिंग", "es": "Arquitectura Neural Basada en Transformers y Escalado de Capas de Atención"},
    {"en": "Hypersonic Aerodynamic Fluid Dynamics & Thermal Stress", "fr": "Dynamique des Fluides Aérodynamique Hypersonique et Stress Thermique", "hi": "हाइपरसोनिक एयरोडायनामिक द्रव गतिशीलता और थर्मल तनाव", "mr": "हायपरसोनिक एरोडायनामिक फ्लूइड डायनॅमिक्स आणि थर्मल स्ट्रेस", "es": "Dinámica de Fluidos Aerodinámica Hipersónica y Estrés Térmico"},
    {"en": "Edge-Computing Microkernel Isolation Operating Systems", "fr": "Systèmes d'Exploitation à Isolation de Micro-noyau pour l'Informatique en Périphérie", "hi": "एज-कंप्यूटिंग माइक्रोकर्नेल आइसोलेशन ऑपरेटिंग सिस्टम", "mr": "एज-कंप्युटिंग मायक्रोकर्नल आयसोलेशन ऑपरेटिंग सिस्टम", "es": "Sistemas Operativos de Aislamiento de Micronúcleo para Informática en la Periferia"},
    {"en": "Cybersecurity Zero-Trust Network Architecture Enforcement", "fr": "Application de l'Architecture de Réseau de Cybersécurité Zéro-Trust", "hi": "साइबर सुरक्षा ज़ीरो-ट्रस्ट नेटवर्क आर्किटेक्चर प्रवर्तन", "mr": "सायबर सुरक्षा झिरो-ट्रस्ट नेटवर्क आर्किटेक्चर अंमलबजावणी", "es": "Aplicación de la Arquitectura de Red de Seguridad Informática de Cero Confianza"},
    {"en": "Cloud-Native Distributed Database Conflict-Free Replicas", "fr": "Répliques de Bases de Données Distribuées Natives du Cloud Sans Conflit", "hi": "क्लाउड-नेटिव वितरित डेटाबेस संघर्ष-मुक्त प्रतिकृतियां", "mr": "क्लाउड-नेटिव्ह वितरित डेटाबेस संघर्ष-मुक्त रेप्लिकस", "es": "Réplicas Sin Conflictos de Bases de Datos Distribuidas Nativas de la Nube"}
]

def get_english_text(topic, idx):
    return (
        f"Structural architecture analysis document context profile focusing specifically on {topic}. "
        f"This complete specification serves as an operational blueprint for verifying large language model processing capabilities under dense data footprints. "
        f"The implementation matrix defines how system nodes navigate core engineering limits inside complex computational deployments. "
        f"Section {idx}.1 outlines the primary infrastructure setup, asserting that engineering teams must establish precise parameters early to avoid structural convergence overhead. "
        f"By configuring specialized orchestration layers, developers ensure that memory allocations remain bounded, preventing critical heap exhaustion during peak operational windows. "
        f"Furthermore, continuous validation loops must be maintained across all downstream dependencies to identify degradation pathways before they impact systemic safety metrics. "
        f"Section {idx}.2 explicitly addresses mathematical scaling optimizations. When horizontal scaling strategies are deployed across cloud cluster layouts, "
        f"asynchronous network latency guarantees can quickly degrade without strict congestion window bounds. "
        f"Engineers are highly encouraged to implement deterministic data processing queues that decouple heavy analytical ingestion tasks from synchronous execution loops. "
        f"This precise isolation structure guarantees strict predictability. In addition, deep integration testing remains mandatory to capture subtle behavioral regressions "
        f"that standard evaluation suites might omit. Section {idx}.3 details error containment strategies. When unexpected failure cascades ripple through edge nodes, "
        f"circuit breakers must trigger instantly to preserve core system integrity and state machine consistency. "
        f"Failing to enforce these deterministic validation boundaries results in cascading failures, structural corruption, and unrecoverable split-brain anomalies across clusters. "
        f"Ultimately, verifying this entire pipeline requires consistent testing under maximal length constraints, proving that the runtime platform handles extreme processing densities without performance degradation. "
    ) * 4  # Expanded to fulfill the ~1,000 English tokens footprint

def get_french_text(topic, idx):
    return (
        f"Profil de contexte du document d'analyse de l'architecture structurelle se concentrant spécifiquement sur {topic}. "
        f"Cette spécification complète sert de modèle opérationnel pour vérifier les capacités de traitement des modèles de langage à grande échelle sous des empreintes de données denses. "
        f"La matrice de mise en œuvre définit comment les nœuds du système naviguent dans les limites d'ingénierie fondamentales au sein de déploiements informatiques complexes. "
        f"La section {idx}.1 décrit la configuration principale de l'infrastructure, permettant aux équipes d'ingénierie d'établir des paramètres précis dès le départ afin d'éviter les surcharges de convergence structurelle. "
        f"En configurant des couches d'orchestration spécialisées, les développeurs s'assurent que les allocations de mémoire restent limitées, évitant ainsi l'épuisement critique du tas de mémoire pendant les fenêtres opérationnelles de pointe. "
        f"De plus, des boucles de validation continue doivent être maintenues sur toutes les dépendances en avant pour identifier les voies de dégradation avant qu'elles n'affectent les mesures de sécurité systémique. "
        f"La section {idx}.2 traite explicitement des optimisations de mise à l'échelle mathématique. Lorsque des stratégies de mise à l'échelle horizontale sont déployées sur des topologies de clusters cloud, "
        f"les garanties de latence réseau asynchrone peuvent rapidement se dégrader sans limites strictes de fenêtre de congestion. "
        f"Les ingénieurs sont vivement encouragés à mettre en œuvre des files d'attente de traitement de données déterministes qui découplent les tâches lourdes d'ingestion analytique des boucles d'exécution synchrones. "
        f"Cette structure d'isolement précise garantit une prévisibilité stricte. De plus, des tests d'intégration approfondis restent obligatoires pour capturer les régressions comportementales subtiles "
        f"que les suites d'évaluation standard pourraient omettre. La section {idx}.3 détaille les stratégies de confinement des erreurs. Lorsque des cascades de défaillances inattendues se propagent à travers les nœuds périphériques, "
        f"les disjoncteurs doivent se déclencher instantanément pour préserver l'intégrité du système central et la cohérence de la machine d'état. "
        f"Le non-respect de ces limites de validation déterministes entraîne des défaillances en cascade, une corruption structurelle et des anomalies de fractionnement de cerveau irrécupérables dans les clusters. "
        f"En fin de compte, la vérification de l'ensemble de ce pipeline nécessite des tests cohérents sous des contraintes de longueur maximale, prouvant que la plateforme d'exécution gère des densités de traitement extrêmes sans dégradation des performances. "
    ) * 4

def get_hindi_text(topic, idx):
    return (
        f"संरचनात्मक वास्तुकला विश्लेषण दस्तावेज़ संदर्भ प्रोफ़ाइल विशेष रूप से {topic} पर केंद्रित है। "
        f"यह संपूर्ण विनिर्देश घने डेटा पदचिह्नों के तहत बड़े भाषा मॉडल प्रसंस्करण क्षमताओं को सत्यापित करने के लिए एक परिचालन खाका के रूप में कार्य करता है। "
        f"कार्यान्वयन मैट्रिक्स परिभाषित करता है कि सिस्टम नोड्स जटिल कम्प्यूटेशनल परिनियोजन के भीतर मुख्य इंजीनियरिंग सीमाओं को कैसे नेविगेट करते हैं। "
        f"धारा {idx}.1 प्राथमिक बुनियादी ढांचे के सेटअप की रूपरेखा तैयार करती है, जिसमें कहा गया है कि इंजीनियरिंग टीमों को संरचनात्मक अभिसरण ओवरहेड से बचने के लिए शुरुआती चरणों में सटीक पैरामीटर स्थापित करने चाहिए। "
        f"विशेष ऑर्केस्ट्रेशन परतों को कॉन्फ़िगर करके, डेवलपर्स यह सुनिश्चित करते हैं कि मेमोरी आवंटन सीमित रहे, जिससे चरम परिचालन खिड़कियों के दौरान महत्वपूर्ण हीप थकावट को रोका जा सके। "
        f"इसके अलावा, व्यवस्थित सुरक्षा मेट्रिक्स को प्रभावित करने से पहले गिरावट के मार्गों की पहचान करने के लिए सभी डाउनस्ट्रीम निर्भरताओं में निरंतर सत्यापन लूप बनाए रखा जाना चाहिए। "
        f"धारा {idx}.2 स्पष्ट रूप से गणितीय स्केलिंग अनुकूलन को संबोधित करती है। जब क्लाउड क्लस्टर लेआउट में क्षैतिज स्केलिंग रणनीतियों को तैनात किया जाता है, "
        f"तो सख्त भीड़ खिड़की सीमाओं के बिना एसिंक्रोनस नेटवर्क विलंबता गारंटी जल्दी से खराब हो सकती है। "
        f"इंजीनियरों को नियतात्मक डेटा प्रोसेसिंग कतारों को लागू करने के लिए दृढ़ता से प्रोत्साहित किया जाता है जो सिंक्रोनस निष्पादन लूप से भारी विश्लेषणात्मक अंतर्ग्रहण कार्यों को अलग करते हैं। "
        f"यह सटीक अलगाव संरचना सख्त पूर्वानुमेयता की गारंटी देती है। इसके अतिरिक्त, सूक्ष्म व्यवहारिक प्रतिगमन को पकड़ने के लिए गहन एकीकरण परीक्षण अनिवार्य रहता है "
        f"जिसे मानक मूल्यांकन सूट छोड़ सकते हैं। धारा {idx}.3 त्रुटि रोकथाम रणनीतियों का विवरण देती है। जब अप्रत्याशित विफलता कैस्केड किनारे के नोड्स के माध्यम से फैलती है, "
        f"तो कोर सिस्टम अखंडता और राज्य मशीन स्थिरता को बनाए रखने के लिए सर्किट ब्रेकर तुरंत ट्रिगर होने चाहिए। "
        f"इन नियतात्मक सत्यापन सीमाओं को लागू करने में विफल रहने के परिणामस्वरूप क्लस्टर में कैस्केडिंग विफलताएं, संरचनात्मक भ्रष्टाचार और अपरिवर्तनीय स्प्लिट-ब्रेन विसंगतियां होती हैं। "
        f"अंततः, इस संपूर्ण पाइपलाइन को सत्यापित करने के लिए अधिकतम लंबाई बाधाओं के तहत लगातार परीक्षण की आवश्यकता होती है, जो साबित करती है कि रनटाइम प्लेटफॉर्म प्रदर्शन में गिरावट के बिना अत्यधिक प्रसंस्करण घनत्व को संभालता है। "
    ) * 3

def get_marathi_text(topic, idx):
    return (
        f"संरचनात्मक आर्किटेक्चर विश्लेषण दस्तऐवज संदर्भ प्रोफाइल विशेषतः {topic} वर केंद्रित आहे. "
        f"हे संपूर्ण तपशील दाट डेटा फूटप्रिंट्स अंतर्गत मोठ्या भाषा मॉडेल प्रक्रिया क्षमतेची पडताळणी करण्यासाठी एक ऑपरेशनल ब्लूप्रिंट म्हणून काम करते. "
        f"अमलबजावणी मॅट्रिक्स हे परिभाषित करते की सिस्टम नोड्स जटिल संगणकीय उपयोजनांमध्ये मुख्य अभियांत्रिकी मर्यादा कशा नेविगेट करतात. "
        f"विभाग {idx}.1 प्राथमिक पायाभूत सुविधांच्या सेटअपची रूपरेषा सांगतो, ज्यामध्ये असे म्हटले आहे की अभियांत्रिकी संघांनी संरचनात्मक अभिसरण ओव्हरहेड टाळण्यासाठी सुरुवातीलाच अचूक पॅरामीटर्स स्थापित केले पाहिजेत. "
        f"विशेष ऑर्केस्ट्रेशन स्तर कॉन्फिगर करून, डेव्हलपर्स हे सुनिश्चित करतात की मेमरी वाटप मर्यादित राहील, ज्यामुळे पीक ऑपरेशनल विंडो दरम्यान गंभीर हीप संपणे टाळता येईल. "
        f"याव्यतिरिक्त, पद्धतशीर सुरक्षा मेट्रिक्सवर परिणाम करण्यापूर्वी निकृष्टतेचे मार्ग ओळखण्यासाठी सर्व डाउनस्ट्रीम अवलंबनांमध्ये सतत प्रमाणीकरण लूप राखले पाहिजेत. "
        f"विभाग {idx}.2 स्पष्टपणे गणितीय स्केलिंग ऑप्टिमायझेशन संबोधित करतो. जेव्हा क्लाउड क्लस्टर लेआउटमध्ये क्षैतिज स्केलिंग धोरणे तैनात केली जातात, "
        f"तेव्हा कडक गर्दीच्या विंडो मर्यादांशिवाय असिंक्रोनस नेटवर्क लेटेंसी हमी पटकन खराब होऊ शकते. "
        f"अभियंत्यांना डिटरमिनिस्टिक डेटा प्रोसेसिंग रांगा लागू करण्यासाठी जोरदार प्रोत्साहन दिले जाते जे सिंक्रोनस एक्झिक्यूशन लूपपासून जड विश्लेषणात्मक अंतर्ग्रहण कार्ये वेगळे करतात. "
        f"ही अचूक अलगाव रचना कडक अंदाज वर्तवण्याची हमी देते. याव्यतिरिक्त, सखोल एकीकरण चाचणी अनिवार्य राहते जी मानक मूल्यमापन संच वगळू शकतात. "
        f"विभाग {idx}.3 त्रुटी नियंत्रण धोरणांचा तपशील देतो. जेव्हा अनपेक्षित अपयशाचे कॅस्केड काठावरील नोड्समधून पसरतात, "
        f"तेव्हा कोर सिस्टम अखंडता आणि स्टेट मशीन सुसंगतता टिकवून ठेवण्यासाठी सर्किट ब्रेकर्स त्वरित ट्रिगर झाले पाहिजेत. "
        f"या डिटरमिनिस्टिक प्रमाणीकरण मर्यादा लागू करण्यात अयशस्वी झाल्यास क्लस्टरमध्ये कॅस्केडिंग अपयश, संरचनात्मक भ्रष्टाचार आणि न भरून येणारे स्प्लिट-ब्रेन विसंगती उद्भवतात. "
        f"सरतेशेवटी, या संपूर्ण पाइपलाइनची पडताळणी करण्यासाठी कमाल लांबीच्या मर्यादांखाली सातत्यपूर्ण चाचणी आवश्यक आहे, हे सिद्ध करते की रनटाइम प्लॅटफॉर्म कार्यक्षमतेत घट न करता अत्यंत प्रक्रिया घनता हाताळतो. "
    ) * 3

def get_spanish_text(topic, idx):
    return (
        f"Perfil de contexto del documento de análisis de arquitectura estructural que se centra específicamente en {topic}. "
        f"Esta especificación completa sirve como un plano operativo para verificar las capacidades de procesamiento de modelos de lenguaje grande bajo huellas de datos densas. "
        f"La matriz de implementación define cómo los nodos del sistema navegan por los límites de ingeniería centrales dentro de implementaciones informáticas complejas. "
        f"La Sección {idx}.1 describe la configuración de la infraestructura primaria, afirmando que los equipos de ingeniería deben establecer parámetros precisos de manera temprana para evitar la sobrecarga de conversión estructural. "
        f"Al configurar capas de orquestación especializadas, los desarrolladores garantizan que las asignaciones de memoria permanezcan limitadas, lo que evita el agotamiento crítico del montón durante las ventanas operativas pico. "
        f"Además, se deben mantener bucles de validación continua en todas las dependencias posteriores para identificar vías de degradación antes de que afecten las métricas de seguridad sistémica. "
        f"La Sección {idx}.2 aborda explícitamente las optimizaciones de escalado matemático. Cuando se implementan estrategias de escalado horizontal en diseños de clústeres en la nube, "
        f"las garantías de latencia de red asíncrona pueden degradarse rápidamente sin límites estrictos de ventana de congestión. "
        f"Se recomienda encarecidamente a los ingenieros que implementen colas de procesamiento de datos deterministas que desacoplen las tareas pesadas de ingesta analítica de los bucles de ejecución síncronos. "
        f"Esta estructura de aislamiento precisa garantiza una estricta previsibilidad. Además, las pruebas de integración profunda siguen siendo obligatorias para capturar regresiones de comportamiento sutiles "
        f"que las suites de evaluación estándar podrían omitir. La Sección {idx}.3 detalla las estrategias de contención de errores. Cuando cascadas de fallas inesperadas se propagan a través de los nodos periféricos, "
        f"los disyuntores deben activarse instantáneamente para preservar la integridad del sistema central y la consistencia de la máquina de estados. "
        f"El incumplimiento de estos límites de validación deterministas da como resultado fallas en cadena, corrupción estructural y anomalías irreparables de cerebro dividido en los clústeres. "
        f"En última instancia, la verificación de todo este proceso requiere pruebas consistentes bajo restricciones de longitud máxima, lo que demuestra que la plataforma de ejecución maneja densidades de procesamiento extremas sin degradación del rendimiento. "
    ) * 4

# Initialize dataset structure
output_dataset = {"version": "v2.0", "data": []}

for i in range(1, 301):
    # Rotate through the 10 domains dynamically
    domain_bundle = domains[(i - 1) % 10]
    
    # Assign target language and payload based on exact requested index boundaries
    if 1 <= i <= 30:
        lang_name = "French"
        target_lang_key = "fr"
        target_text_func = get_french_text
    elif 31 <= i <= 60:
        lang_name = "Hindi"
        target_lang_key = "hi"
        target_text_func = get_hindi_text
    elif 61 <= i <= 90:
        lang_name = "Marathi"
        target_lang_key = "mr"
        target_text_func = get_marathi_text
    else:
        lang_name = "Spanish"
        target_lang_key = "es"
        target_text_func = get_spanish_text

    # Generate payloads
    en_input_payload = get_english_text(domain_bundle["en"], i)
    translated_output_payload = target_text_func(domain_bundle[target_lang_key], i)
    
    # Frame entry matching evaluation harness architecture
    qa_block = {
        "context": f"You are an enterprise technical translation engine. Translate the provided source text cleanly into {lang_name} while fully maintaining semantic equivalence and precise technical formatting structures.",
        "qas": [
            {
                "question": f"[Domain Context Block Reference ID: {i:03d}] {en_input_payload}",
                "id": str(uuid.uuid4()),
                "answers": [
                    {
                        "text": f"[Domain Translation Block Reference ID: {i:03d}] {translated_output_payload}",
                        "answer_start": 0
                    }
                ],
                "is_impossible": False
            }
        ]
    }
    
    output_dataset["data"].append({
        "title": f"Stress_Test_Prompt_{i:03d}_{lang_name.upper()}",
        "paragraphs": [qa_block]
    })

# Write the file out to your datasets directory
output_filename = "squad_genai_perf_300_mixed.json"
with open(output_filename, "w", encoding="utf-8") as f:
    json.dump(output_dataset, f, indent=4, ensure_ascii=False)

print(f"🎉 Success! Generated exactly {len(output_dataset['data'])} high-density prompts.")
print(f"📂 Saved to target location: {output_filename}")
