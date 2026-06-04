import json
import uuid
import random
from pathlib import Path


OUTPUT_FILE = "translation_stress_dataset_fr_300.json"

NUM_PROMPTS = 300

TARGET_SOURCE_WORDS = 1000
TARGET_TARGET_WORDS = 1000


domains = [
    (
        "API Management",
        "The enterprise API platform manages distributed services through secure gateways, authentication layers, monitoring systems, and automated lifecycle controls.",
        "La plateforme API d'entreprise gère les services distribués grâce à des passerelles sécurisées, des couches d'authentification, des systèmes de surveillance et des contrôles automatisés du cycle de vie."
    ),

    (
        "Cloud Infrastructure",
        "Cloud infrastructure provides scalable computing resources through automated provisioning, virtualization technologies, networking components, and reliability engineering practices.",
        "L'infrastructure cloud fournit des ressources informatiques évolutives grâce au provisionnement automatisé, aux technologies de virtualisation, aux composants réseau et aux pratiques d'ingénierie de fiabilité."
    ),

    (
        "Kubernetes Operations",
        "Container orchestration platforms coordinate workloads across clusters using scheduling policies, resource allocation mechanisms, service discovery, and deployment automation.",
        "Les plateformes d'orchestration de conteneurs coordonnent les charges de travail dans les clusters grâce aux politiques de planification, aux mécanismes d'allocation des ressources, à la découverte de services et à l'automatisation des déploiements."
    ),

    (
        "Data Engineering",
        "Modern data pipelines process information through ingestion frameworks, transformation stages, validation workflows, storage systems, and analytical processing engines.",
        "Les pipelines modernes de données traitent les informations grâce aux frameworks d'ingestion, aux étapes de transformation, aux workflows de validation, aux systèmes de stockage et aux moteurs analytiques."
    ),

    (
        "Machine Learning Operations",
        "Machine learning platforms manage model deployment, monitoring, version control, evaluation pipelines, and continuous improvement processes.",
        "Les plateformes d'apprentissage automatique gèrent le déploiement des modèles, la surveillance, le contrôle des versions, les pipelines d'évaluation et les processus d'amélioration continue."
    ),

    (
        "Cyber Security",
        "Security architecture protects enterprise systems through encryption, identity management, access governance, threat detection, and incident response mechanisms.",
        "L'architecture de sécurité protège les systèmes d'entreprise grâce au chiffrement, à la gestion des identités, à la gouvernance des accès, à la détection des menaces et aux mécanismes de réponse aux incidents."
    ),

    (
        "Database Systems",
        "Database platforms provide reliable information management using indexing strategies, transaction processing, replication methods, and consistency controls.",
        "Les plateformes de bases de données assurent une gestion fiable des informations grâce aux stratégies d'indexation, au traitement transactionnel, aux méthodes de réplication et aux contrôles de cohérence."
    ),

    (
        "Observability",
        "Observability frameworks analyze system behavior using telemetry collection, logging pipelines, performance metrics, tracing mechanisms, and operational dashboards.",
        "Les frameworks d'observabilité analysent le comportement des systèmes grâce à la collecte de télémétrie, aux pipelines de journalisation, aux métriques de performance, au traçage et aux tableaux de bord opérationnels."
    )
]


extra_en = [
    "Engineering teams establish precise operational standards before production deployment.",
    "Continuous validation ensures reliability across distributed environments.",
    "Automated monitoring identifies abnormal patterns and prevents service degradation.",
    "Performance optimization improves resource utilization and reduces latency.",
    "Governance procedures maintain compliance and operational consistency.",
    "Recovery mechanisms protect critical workloads during unexpected failures."
]


extra_fr = [
    "Les équipes d'ingénierie établissent des normes opérationnelles précises avant le déploiement en production.",
    "La validation continue garantit la fiabilité dans les environnements distribués.",
    "La surveillance automatisée identifie les comportements anormaux et empêche la dégradation des services.",
    "L'optimisation des performances améliore l'utilisation des ressources et réduit la latence.",
    "Les procédures de gouvernance maintiennent la conformité et la cohérence opérationnelle.",
    "Les mécanismes de récupération protègent les charges critiques lors des défaillances inattendues."
]


def expand(text, target_words):

    words = text.split()

    result = []

    i = 0

    while len(result) < target_words:

        result.extend(words)

        if i < len(extra_en):
            result.extend(extra_en[i].split())

        i = (i + 1) % len(extra_en)

    return " ".join(result[:target_words])


def build_dataset():

    dataset = []

    random.seed(42)

    for idx in range(NUM_PROMPTS):

        domain, en_seed, fr_seed = random.choice(domains)

        source = expand(en_seed, TARGET_SOURCE_WORDS)
        target = expand(fr_seed, TARGET_TARGET_WORDS)

        item = {

            "title": f"Translation_Stress_Test_{idx+1:03d}_FRENCH",

            "paragraphs": [

                {
                    "context":
                        "You are an enterprise technical translation engine. "
                        "Translate English technical documentation into French "
                        "while preserving meaning, terminology, formatting and structure.",


                    "qas": [

                        {
                            "question":
                                f"Domain: {domain}\n\n"
                                f"Translate the following technical content into French:\n\n"
                                f"{source}",


                            "id": str(uuid.uuid4()),


                            "answers": [
                                {
                                    "text": target,
                                    "answer_start": 0
                                }
                            ],

                            "is_impossible": False
                        }
                    ]
                }
            ]
        }

        dataset.append(item)


    return {
        "version": "v2.0",
        "data": dataset
    }



if __name__ == "__main__":

    data = build_dataset()

    Path(OUTPUT_FILE).write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


    print("Generated:")
    print(OUTPUT_FILE)
    print("Samples:", NUM_PROMPTS)
    print("Source tokens approx:", TARGET_SOURCE_WORDS)
    print("Target tokens approx:", TARGET_TARGET_WORDS)
