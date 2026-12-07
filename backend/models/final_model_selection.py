FINAL_MODEL_SELECTION = {
    "diabetes": {
        "model_name": "Random Forest",
        "model_file": "random_forest.joblib",
        "target_classes": {
            0: "No Diabetes",
            1: "Diabetes"
        }
    },
    "heart": {
        "model_name": "Random Forest",
        "model_file": "heart_random_forest.joblib",
        "target_classes": {
            0: "No Heart Disease",
            1: "Heart Disease"
        }
    },
    "kidney": {
        "model_name": "Random Forest",
        "model_file": "kidney_random_forest_final.joblib",
        "target_classes": {
            0: "Not CKD",
            1: "CKD"
        }
    },
    "liver": {
        "model_name": "SVM",
        "model_file": "liver_svm.joblib",
        "target_classes": {
            0: "No Liver Disease",
            1: "Liver Disease"
        }
    }
}