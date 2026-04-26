# This file is a dictionary mapping each disease class name
# to its treatment/solution info
# The keys must EXACTLY match the folder names from PlantVillage dataset

DISEASE_SOLUTIONS = {

    "Tomato_Late_blight": {
        "common_name": "Tomato Late Blight",
        "cause": "Fungus-like organism: Phytophthora infestans",
        "symptoms": "Dark brown lesions on leaves and stems, white mold under leaves",
        "solutions": [
            "Remove and destroy all infected plant parts immediately.",
            "Apply copper-based fungicide every 7–10 days.",
            "Avoid overhead watering — use drip irrigation instead.",
            "Improve air circulation by pruning lower leaves."
        ],
        "prevention": "Use certified disease-free seeds and resistant varieties.",
        "severity": "high"
    },

    "Tomato_Early_blight": {
        "common_name": "Tomato Early Blight",
        "cause": "Fungus: Alternaria solani",
        "symptoms": "Dark spots with concentric rings (target pattern) on older leaves",
        "solutions": [
            "Apply fungicide containing chlorothalonil or mancozeb.",
            "Remove lower infected leaves and dispose of them away from garden.",
            "Mulch around plants to prevent soil splash.",
            "Water at the base of plants in the morning."
        ],
        "prevention": "Rotate crops every 2–3 years, avoid planting tomatoes in same spot.",
        "severity": "medium"
    },

    "Tomato_healthy": {
        "common_name": "Healthy Tomato",
        "cause": "None",
        "symptoms": "No disease detected",
        "solutions": [
            "Continue regular watering and fertilization schedule.",
            "Monitor weekly for early signs of pest or disease.",
            "Maintain proper spacing for good airflow."
        ],
        "prevention": "Keep up current care routine.",
        "severity": "none"
    },

    "Potato_Late_blight": {
        "common_name": "Potato Late Blight",
        "cause": "Oomycete: Phytophthora infestans",
        "symptoms": "Water-soaked dark lesions on leaves, white downy growth underneath",
        "solutions": [
            "Apply preventive fungicides (metalaxyl or chlorothalonil) before symptoms appear.",
            "Destroy infected tubers — do not compost them.",
            "Hill soil around plants to protect tubers from spores.",
            "Harvest promptly when vines die."
        ],
        "prevention": "Plant certified disease-free seed potatoes, use resistant varieties.",
        "severity": "high"
    },

    "Potato_Early_blight": {
        "common_name": "Potato Early Blight",
        "cause": "Fungus: Alternaria solani",
        "symptoms": "Brown spots with yellow halos on lower/older leaves",
        "solutions": [
            "Apply mancozeb or chlorothalonil fungicide every 7–10 days.",
            "Remove and destroy affected leaves.",
            "Ensure adequate potassium fertilization — deficiency increases susceptibility.",
            "Avoid excessive nitrogen which promotes lush growth vulnerable to blight."
        ],
        "prevention": "Use certified seed potatoes, practice crop rotation.",
        "severity": "medium"
    },

    "Potato_healthy": {
        "common_name": "Healthy Potato",
        "cause": "None",
        "symptoms": "No disease detected",
        "solutions": ["Continue current care routine.", "Monitor for early blight signs weekly."],
        "prevention": "Maintain good soil health and drainage.",
        "severity": "none"
    },

    "Corn_(maize)_Common_rust_": {
        "common_name": "Corn Common Rust",
        "cause": "Fungus: Puccinia sorghi",
        "symptoms": "Small, oval, brick-red pustules scattered on both leaf surfaces",
        "solutions": [
            "Apply triazole or strobilurin fungicides at first sign of pustules.",
            "Plant rust-resistant hybrid varieties next season.",
            "Scout fields regularly, especially in cool humid weather.",
            "Avoid excessive nitrogen fertilization."
        ],
        "prevention": "Use resistant hybrids, plant early to avoid high-risk weather windows.",
        "severity": "medium"
    },

    "Corn_(maize)_healthy": {
        "common_name": "Healthy Corn",
        "cause": "None",
        "symptoms": "No disease detected",
        "solutions": ["Maintain fertilization schedule.", "Monitor for rust or blight weekly."],
        "prevention": "Use resistant varieties and balanced nutrition.",
        "severity": "none"
    },

    "Apple_scab": {
        "common_name": "Apple Scab",
        "cause": "Fungus: Venturia inaequalis",
        "symptoms": "Olive-green to brown velvety spots on leaves and fruit",
        "solutions": [
            "Apply fungicide (captan or myclobutanil) starting at bud break.",
            "Rake and destroy fallen leaves in autumn to remove spore source.",
            "Prune trees to improve sunlight and air circulation.",
            "Spray every 10 days during wet weather."
        ],
        "prevention": "Plant scab-resistant apple varieties.",
        "severity": "medium"
    },

    "Apple_healthy": {
        "common_name": "Healthy Apple",
        "cause": "None",
        "symptoms": "No disease detected",
        "solutions": ["Continue standard orchard care.", "Prune annually for airflow."],
        "prevention": "Regular monitoring and preventive fungicide schedule.",
        "severity": "none"
    },

    # Add remaining 28 classes the same way...
    # Full list: https://www.kaggle.com/datasets/emmarex/plantdisease
}


def get_solution(class_name):
    """
    Look up disease info by class name.
    Falls back to a generic response if class not found in database.
    """
    return DISEASE_SOLUTIONS.get(class_name, {
        "common_name": class_name.replace("_", " "),
        "cause": "Unknown",
        "symptoms": "Refer to local agricultural extension office.",
        "solutions": ["Consult a local agronomist for proper diagnosis and treatment."],
        "prevention": "Practice general crop hygiene and monitoring.",
        "severity": "unknown"
    })