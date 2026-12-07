
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  HeartPulse,
  LayoutDashboard,
  History,
  LogOut,
  Menu,
  X,
  UserRound,
  Activity,
  FileText,
  ArrowRight,
  ShieldCheck,
  RefreshCw,
  Download,
  ChevronLeft,
  Stethoscope
} from "lucide-react";

import {
  getCurrentUser,
  updatePatientProfile,
  logoutUser,
  getDiseaseSchema,
  createDiseasePrediction,
  extractMedicalReport,
  getPredictionHistory,
  getPredictionDetail,
  downloadPredictionReport
} from "../services/api";

import "./PatientDashboard.css";

const diseases = [
  {
    name: "Diabetes",
    key: "diabetes",
    desc: "Blood glucose and diabetes risk assessment",
    color: "diabetes"
  },
  {
    name: "Kidney Disease",
    key: "kidney",
    desc: "Kidney function and health assessment",
    color: "kidney"
  },
  {
    name: "Heart Disease",
    key: "heart",
    desc: "Cardiovascular health risk assessment",
    color: "heart"
  },
  {
    name: "Liver Disease",
    key: "liver",
    desc: "Liver function and health assessment",
    color: "liver"
  }
];

const menu = [
  { name: "Overview", icon: LayoutDashboard },
  { name: "New Prediction", icon: Activity },
  { name: "Prediction History", icon: History },
  { name: "My Profile", icon: UserRound }
];

const formatLabel = (value) =>
  String(value)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());

const formatProbability = (value) => {
  if (value === null || value === undefined) {
    return "Not available";
  }

  const number = Number(value);

  if (Number.isNaN(number)) {
    return "Not available";
  }

  return `${(number * 100).toFixed(2)}%`;
};

const getFeatureName = (feature) =>
  typeof feature === "string"
    ? feature
    : feature?.name || "";

const getPatientFriendlyResult = (result) => {
  const diseaseNames = {
    diabetes: "Diabetes",
    heart: "Heart Disease",
    kidney: "Chronic Kidney Disease",
    liver: "Liver Disease"
  };

  const diseaseKey = String(result?.disease || "").toLowerCase();
  const diseaseName =
    diseaseNames[diseaseKey] || formatLabel(diseaseKey);

  const predictionCode = Number(
    result?.prediction_code ?? result?.prediction
  );

  if (predictionCode !== 0 && predictionCode !== 1) {
    return {
      title: "Prediction Result",
      explanation: "The prediction result could not be interpreted.",
      positive: null
    };
  }

  const positive = predictionCode === 1;

  return {
    title: positive
      ? `${diseaseName} Detected`
      : `${diseaseName} Not Detected`,

    explanation: positive
      ? `The AI model has predicted a positive result for ${diseaseName.toLowerCase()}. Please consult a qualified healthcare professional for further evaluation.`
      : `The AI model has not predicted ${diseaseName.toLowerCase()} based on the information provided. Continue routine health monitoring and consult your healthcare professional if you have concerns.`,

    positive
  };
};

const prepareFeatureValue = (value) => {
  const trimmed = String(value).trim();

  if (trimmed === "") return "";

  if (/^-?\d+(\.\d+)?$/.test(trimmed)) {
    return Number(trimmed);
  }

  return trimmed;
};

// USER-FRIENDLY PARAMETER LABELS, RANGES AND UNITS
const parameterInfo = {
  diabetes: {
    pregnancies: {
      label: "Number of Pregnancies",
      placeholder: "e.g. 2",
      range: "Reference: 0–5 (varies by individual)",
      unit: "Count"
    },
    glucose: {
      label: "Blood Glucose",
      placeholder: "e.g. 100",
      range: "Fasting reference: 70–99",
      unit: "mg/dL"
    },
    bloodpressure: {
      label: "Diastolic Blood Pressure",
      placeholder: "e.g. 80",
      range: "Reference: approximately 60–80",
      unit: "mmHg"
    },
    skinthickness: {
      label: "Skin Thickness",
      placeholder: "Enter skin thickness",
      range: "No universal reference range for this model",
      unit: "mm"
    },
    insulin: {
      label: "Serum Insulin",
      placeholder: "e.g. 85",
      range: "Reference varies with fasting status and laboratory",
      unit: "µU/mL"
    },
    bmi: {
      label: "Body Mass Index (BMI)",
      placeholder: "e.g. 24.5",
      range: "General adult reference: 18.5–24.9",
      unit: "kg/m²"
    },
    diabetespedigreefunction: {
      label: "Diabetes Pedigree Function",
      placeholder: "Enter pedigree function value",
      range: "Dataset-derived score; no clinical normal range",
      unit: "Score"
    },
    age: {
      label: "Age",
      placeholder: "e.g. 25",
      range: "Enter your actual age",
      unit: "Years"
    }
  },

  kidney: {
    age: {
      label: "Age",
      placeholder: "e.g. 25",
      range: "Enter your actual age",
      unit: "Years"
    },
    bp: {
      label: "Blood Pressure",
      placeholder: "e.g. 80",
      range: "Typical adult systolic reference: approximately 90–120",
      unit: "mmHg"
    },
    sg: {
      label: "Specific Gravity",
      placeholder: "e.g. 1.020",
      range: "Reference: approximately 1.005–1.030",
      unit: "Ratio"
    },
    al: {
      label: "Urine Albumin",
      placeholder: "Enter albumin category (0–5)",
      range: "Dataset scale: 0–5",
      unit: "Category"
    },
    su: {
      label: "Urine Sugar",
      placeholder: "Enter sugar category (0–5)",
      range: "Dataset scale: 0–5",
      unit: "Category"
    },
    bgr: {
      label: "Blood Glucose Random",
      placeholder: "e.g. 100",
      range: "Reference varies with meal timing",
      unit: "mg/dL"
    },
    bu: {
      label: "Blood Urea",
      placeholder: "e.g. 30",
      range: "Typical reference: approximately 15–40",
      unit: "mg/dL"
    },
    sc: {
      label: "Serum Creatinine",
      placeholder: "e.g. 1.0",
      range: "Typical adult reference: approximately 0.6–1.3",
      unit: "mg/dL"
    },
    sod: {
      label: "Serum Sodium",
      placeholder: "e.g. 140",
      range: "Reference: 135–145",
      unit: "mEq/L"
    },
    pot: {
      label: "Serum Potassium",
      placeholder: "e.g. 4.5",
      range: "Reference: 3.5–5.0",
      unit: "mEq/L"
    },
    hemo: {
      label: "Hemoglobin",
      placeholder: "e.g. 14",
      range: "Varies by sex and laboratory",
      unit: "g/dL"
    },
    pcv: {
      label: "Packed Cell Volume",
      placeholder: "e.g. 42",
      range: "Varies by sex and laboratory",
      unit: "%"
    },
    wbcc: {
      label: "White Blood Cell Count",
      placeholder: "e.g. 8000",
      range: "Reference: approximately 4,000–11,000",
      unit: "cells/µL"
    },
    rbcc: {
      label: "Red Blood Cell Count",
      placeholder: "e.g. 5.0",
      range: "Varies by sex and laboratory",
      unit: "million cells/µL"
    },
    rbc: {
      label: "Red Blood Cells",
      placeholder: "normal or abnormal",
      range: "Dataset categories: normal / abnormal",
      unit: "Category"
    },
    pc: {
      label: "Pus Cells",
      placeholder: "normal or abnormal",
      range: "Dataset categories: normal / abnormal",
      unit: "Category"
    },
    pcc: {
      label: "Pus Cell Clumps",
      placeholder: "present or notpresent",
      range: "Dataset categories: present / notpresent",
      unit: "Category"
    },
    ba: {
      label: "Bacteria",
      placeholder: "present or notpresent",
      range: "Dataset categories: present / notpresent",
      unit: "Category"
    },
    htn: {
      label: "Hypertension",
      placeholder: "yes or no",
      range: "Select according to medical history",
      unit: "Category"
    },
    dm: {
      label: "Diabetes Mellitus",
      placeholder: "yes or no",
      range: "Select according to medical history",
      unit: "Category"
    },
    cad: {
      label: "Coronary Artery Disease",
      placeholder: "yes or no",
      range: "Select according to medical history",
      unit: "Category"
    },
    appet: {
      label: "Appetite",
      placeholder: "good or poor",
      range: "Dataset categories: good / poor",
      unit: "Category"
    },
    pe: {
      label: "Pedal Edema",
      placeholder: "yes or no",
      range: "Dataset categories: yes / no",
      unit: "Category"
    },
    ane: {
      label: "Anemia",
      placeholder: "yes or no",
      range: "Dataset categories: yes / no",
      unit: "Category"
    }
  },

  heart: {
    age: {
      label: "Age",
      placeholder: "e.g. 45",
      range: "Enter your actual age",
      unit: "Years"
    },
    sex: {
      label: "Biological Sex",
      placeholder: "Enter dataset-accepted value",
      range: "Check the model's accepted category encoding",
      unit: "Category"
    },
    cp: {
      label: "Chest Pain Type",
      placeholder: "Enter chest pain category",
      range: "Dataset categories: 0–3",
      unit: "Category"
    },
    trestbps: {
      label: "Resting Blood Pressure",
      placeholder: "e.g. 120",
      range: "Typical reference: approximately 90–120",
      unit: "mmHg"
    },
    chol: {
      label: "Serum Cholesterol",
      placeholder: "e.g. 180",
      range: "Desirable total cholesterol: below 200",
      unit: "mg/dL"
    },
    fbs: {
      label: "Fasting Blood Sugar",
      placeholder: "Enter dataset-accepted value",
      range: "Dataset categories: 0 or 1",
      unit: "Category"
    },
    restecg: {
      label: "Resting ECG Result",
      placeholder: "Enter ECG category",
      range: "Dataset categories: 0–2",
      unit: "Category"
    },
    thalach: {
      label: "Maximum Heart Rate Achieved",
      placeholder: "e.g. 150",
      range: "Depends on age and activity",
      unit: "Beats/min"
    },
    exang: {
      label: "Exercise-Induced Angina",
      placeholder: "Enter dataset-accepted value",
      range: "Dataset categories: 0 or 1",
      unit: "Category"
    },
    oldpeak: {
      label: "ST Depression (Oldpeak)",
      placeholder: "e.g. 1.0",
      range: "Model-specific measurement",
      unit: "Value"
    },
    slope: {
      label: "Slope of ST Segment",
      placeholder: "Enter slope category",
      range: "Dataset categories: 0–2",
      unit: "Category"
    },
    ca: {
      label: "Major Vessels (CA)",
      placeholder: "Enter vessel count",
      range: "Dataset categories: 0–4",
      unit: "Count"
    },
    thal: {
      label: "Thalassemia (Thal)",
      placeholder: "Enter thalassemia category",
      range: "Use the categories encoded in your dataset",
      unit: "Category"
    }
  },

  liver: {
    age: {
      label: "Age",
      placeholder: "e.g. 35",
      range: "Enter your actual age",
      unit: "Years"
    },
    gender: {
      label: "Gender",
      placeholder: "Enter dataset-accepted value",
      range: "Use the category encoding expected by your model",
      unit: "Category"
    },
    totalbilirubin: {
      label: "Total Bilirubin",
      placeholder: "e.g. 0.8",
      range: "Typical reference: approximately 0.1–1.2",
      unit: "mg/dL"
    },
    directbilirubin: {
      label: "Direct Bilirubin",
      placeholder: "e.g. 0.2",
      range: "Typical reference: approximately 0.0–0.3",
      unit: "mg/dL"
    },
    alkalinephosphotase: {
      label: "Alkaline Phosphatase (ALP)",
      placeholder: "e.g. 100",
      range: "Varies by age and laboratory",
      unit: "U/L"
    },
    alamineaminotransferase: {
      label: "Alanine Aminotransferase (ALT)",
      placeholder: "e.g. 30",
      range: "Varies by sex and laboratory",
      unit: "U/L"
    },
    aspartateaminotransferase: {
      label: "Aspartate Aminotransferase (AST)",
      placeholder: "e.g. 30",
      range: "Varies by sex and laboratory",
      unit: "U/L"
    },
    totalproteins: {
      label: "Total Proteins",
      placeholder: "e.g. 7.0",
      range: "Typical reference: approximately 6.0–8.3",
      unit: "g/dL"
    },
    albumin: {
      label: "Albumin",
      placeholder: "e.g. 4.0",
      range: "Typical reference: approximately 3.5–5.0",
      unit: "g/dL"
    },
    albuminandglobulinratio: {
      label: "Albumin / Globulin Ratio",
      placeholder: "e.g. 1.2",
      range: "Typical reference: approximately 1.0–2.5",
      unit: "Ratio"
    }
  }
};

// Match backend feature names without changing their original keys
const getParameterInfo = (diseaseKey, featureName) => {
  const normalize = (value) =>
    String(value).toLowerCase().replace(/[^a-z0-9]/g, "");

  const diseaseParameters = parameterInfo[diseaseKey] || {};
  const key = normalize(featureName);

  return (
    diseaseParameters[key] || {
      label: formatLabel(featureName),
      placeholder: `Enter ${formatLabel(featureName)}`,
      range: "Refer to your laboratory report",
      unit: ""
    }
  );
};

export default function PatientDashboard() {
  const navigate = useNavigate();

  // USER AND NAVIGATION
  const [user, setUser] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [activeTab, setActiveTab] = useState("Overview");
  const [error, setError] = useState("");

  // PROFILE
  const [profileForm, setProfileForm] = useState({
    full_name: "",
    phone: "",
    date_of_birth: ""
  });

  const [profileEditing, setProfileEditing] = useState(false);
  const [profileLoading, setProfileLoading] = useState(false);
  const [profileSuccess, setProfileSuccess] = useState("");
  const [profileError, setProfileError] = useState("");

  // PREDICTION
  const [selectedDisease, setSelectedDisease] = useState(null);
  const [schema, setSchema] = useState(null);
  const [formValues, setFormValues] = useState({});
  const [schemaLoading, setSchemaLoading] = useState(false);
  const [predictionLoading, setPredictionLoading] = useState(false);
  const [predictionResult, setPredictionResult] = useState(null);

  // HISTORY
  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [selectedDetail, setSelectedDetail] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);

  // REPORT UPLOAD
  const [selectedFile, setSelectedFile] = useState(null);
  const [extractionLoading, setExtractionLoading] = useState(false);
  const [extractionMessage, setExtractionMessage] = useState("");
  const [extractionResult, setExtractionResult] = useState(null);

  // LOAD USER
  useEffect(() => {
    let mounted = true;

    getCurrentUser()
      .then((data) => {
        if (!mounted) return;

        setUser(data);

        setProfileForm({
          full_name: data.full_name || "",
          phone: data.phone || "",
          date_of_birth: data.date_of_birth || ""
        });
      })
      .catch((err) => {
        if (!mounted) return;

        setError(
          err.response?.data?.detail ||
          "Unable to load profile."
        );
      });

    return () => {
      mounted = false;
    };
  }, []);

  // AGE CALCULATION
  const calculateAge = (dob) => {
    if (!dob) return "";

    const birthDate = new Date(`${dob}T00:00:00`);
    const today = new Date();

    if (
      Number.isNaN(birthDate.getTime()) ||
      birthDate > today
    ) {
      return "";
    }

    let age = today.getFullYear() - birthDate.getFullYear();

    const monthDifference =
      today.getMonth() - birthDate.getMonth();

    if (
      monthDifference < 0 ||
      (monthDifference === 0 &&
        today.getDate() < birthDate.getDate())
    ) {
      age--;
    }

    return age;
  };

  // PROFILE INPUT CHANGE
  const handleProfileChange = (field, value) => {
    setProfileForm((previous) => ({
      ...previous,
      [field]: value
    }));

    setProfileSuccess("");
    setProfileError("");
  };

  // EDIT PROFILE
  const handleProfileEdit = () => {
    if (!user || profileLoading) return;

    setProfileForm({
      full_name: user.full_name || "",
      phone: user.phone || "",
      date_of_birth: user.date_of_birth || ""
    });

    setProfileEditing(true);
    setProfileSuccess("");
    setProfileError("");
  };

  // CANCEL EDITING
  const handleProfileCancel = () => {
    setProfileForm({
      full_name: user?.full_name || "",
      phone: user?.phone || "",
      date_of_birth: user?.date_of_birth || ""
    });

    setProfileEditing(false);
    setProfileError("");
    setProfileSuccess("");
  };

  // SAVE PROFILE - NO FORM SUBMISSION
  const handleProfileSave = async () => {
    if (!profileEditing || profileLoading) return;

    setProfileError("");
    setProfileSuccess("");

    if (!profileForm.full_name.trim()) {
      setProfileError("Please enter your full name.");
      return;
    }

    if (
      profileForm.phone &&
      !/^[0-9+\-\s()]{7,20}$/.test(profileForm.phone)
    ) {
      setProfileError("Please enter a valid mobile number.");
      return;
    }

    if (
      profileForm.date_of_birth &&
      profileForm.date_of_birth >
        new Date().toISOString().split("T")[0]
    ) {
      setProfileError("Date of birth cannot be in the future.");
      return;
    }

    setProfileLoading(true);

    try {
      const updatedUser = await updatePatientProfile({
        full_name: profileForm.full_name.trim(),
        phone: profileForm.phone.trim() || null,
        date_of_birth: profileForm.date_of_birth || null
      });

      setUser(updatedUser);

      setProfileForm({
        full_name: updatedUser.full_name || "",
        phone: updatedUser.phone || "",
        date_of_birth: updatedUser.date_of_birth || ""
      });

      setProfileEditing(false);

      setProfileSuccess(
        "Your profile has been updated successfully."
      );
    } catch (err) {
      setProfileError(
        err.response?.data?.detail ||
        "Unable to update your profile. Please try again."
      );
    } finally {
      setProfileLoading(false);
    }
  };

  // HISTORY
  const loadHistory = async () => {
    setHistoryLoading(true);
    setError("");

    try {
      const data = await getPredictionHistory();
      setHistory(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load prediction history."
      );
    } finally {
      setHistoryLoading(false);
    }
  };

  useEffect(() => {
    if (activeTab === "Prediction History") {
      loadHistory();
    }
  }, [activeTab]);

  // LOGOUT
  const handleLogout = async () => {
    try {
      await logoutUser();
    } finally {
      navigate("/login", { replace: true });
    }
  };

  // TAB CHANGE
  const changeTab = (tab) => {
    setActiveTab(tab);
    setError("");
    setSidebarOpen(false);
  };

  // LOAD DISEASE SCHEMA
  const selectDisease = async (disease) => {
    setSelectedDisease(disease);
    setSchema(null);
    setFormValues({});
    setPredictionResult(null);
    setSelectedDetail(null);
    setSelectedFile(null);
    setExtractionMessage("");
    setExtractionResult(null);
    setSchemaLoading(true);
    setError("");

    try {
      const data = await getDiseaseSchema(disease.key);

      if (!Array.isArray(data.features)) {
        throw new Error("Invalid disease input schema received.");
      }

      const validFeatures = data.features.filter(getFeatureName);

      if (validFeatures.length === 0) {
        throw new Error("No input features found.");
      }

      setSchema({
        ...data,
        features: validFeatures
      });

      const initialValues = {};

      validFeatures.forEach((feature) => {
        initialValues[getFeatureName(feature)] = "";
      });

      setFormValues(initialValues);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.message ||
        "Unable to load disease input fields."
      );
    } finally {
      setSchemaLoading(false);
    }
  };

  // PREDICTION INPUT CHANGE
  const handleInputChange = (feature, value) => {
    setFormValues((previous) => ({
      ...previous,
      [feature]: value
    }));
  };

  // FILE SELECTION
  const handleFileChange = (event) => {
    const file = event.target.files?.[0];

    setError("");
    setExtractionMessage("");
    setExtractionResult(null);

    if (!file) {
      setSelectedFile(null);
      return;
    }

    const allowedExtensions = ["pdf", "jpg", "jpeg", "png"];
    const extension = file.name.split(".").pop().toLowerCase();

    if (!allowedExtensions.includes(extension)) {
      setError("Only PDF, JPG, JPEG and PNG files are supported.");
      event.target.value = "";
      setSelectedFile(null);
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("File size must not exceed 10 MB.");
      event.target.value = "";
      setSelectedFile(null);
      return;
    }

    setSelectedFile(file);
  };

  // EXTRACT REPORT VALUES
  const handleReportExtraction = async () => {
    if (!selectedDisease || !selectedFile || !schema) {
      setError("Please select a medical report first.");
      return;
    }

    setExtractionLoading(true);
    setError("");
    setExtractionMessage("");
    setExtractionResult(null);

    try {
      const result = await extractMedicalReport(
        selectedDisease.key,
        selectedFile
      );

      const extractedValues = result.extracted_values || {};
      const validFeatureNames = schema.features.map(getFeatureName);
      const updatedValues = {};

      Object.entries(extractedValues).forEach(([key, value]) => {
        if (
          validFeatureNames.includes(key) &&
          value !== null &&
          value !== undefined
        ) {
          updatedValues[key] = String(value);
        }
      });

      setFormValues((previous) => ({
        ...previous,
        ...updatedValues
      }));

      setExtractionResult(result);

      setExtractionMessage(
        result.message ||
        `${Object.keys(updatedValues).length} values extracted successfully.`
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to extract values from this report. Please enter values manually."
      );
    } finally {
      setExtractionLoading(false);
    }
  };

  // GENERATE PREDICTION
  const handlePrediction = async (event) => {
    event.preventDefault();

    if (!selectedDisease || !schema || predictionLoading) return;

    const emptyFields = schema.features
      .map(getFeatureName)
      .filter(
        (name) =>
          formValues[name] === undefined ||
          String(formValues[name]).trim() === ""
      );

    if (emptyFields.length > 0) {
      setError(
        `Please complete all fields. Missing: ${emptyFields.join(", ")}`
      );
      return;
    }

    const features = {};

    schema.features.forEach((feature) => {
      const name = getFeatureName(feature);
      features[name] = prepareFeatureValue(formValues[name]);
    });

    setPredictionLoading(true);
    setError("");
    setPredictionResult(null);

    try {
      const result = await createDiseasePrediction(
        selectedDisease.key,
        features
      );

      setPredictionResult(result);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Prediction failed. Please check your input values."
      );
    } finally {
      setPredictionLoading(false);
    }
  };

  // PREDICTION DETAIL
  const openPredictionDetail = async (predictionId) => {
    setDetailLoading(true);
    setError("");
    setSelectedDetail(null);

    try {
      const data = await getPredictionDetail(predictionId);
      setSelectedDetail(data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load prediction details."
      );
    } finally {
      setDetailLoading(false);
    }
  };

  // RESET PREDICTION
  const resetPrediction = () => {
    setSelectedDisease(null);
    setSchema(null);
    setFormValues({});
    setPredictionResult(null);
    setSelectedFile(null);
    setExtractionLoading(false);
    setExtractionMessage("");
    setExtractionResult(null);
    setError("");
  };

  // DOWNLOAD REPORT
  const handleDownloadReport = async (predictionId) => {
    try {
      setError("");
      await downloadPredictionReport(predictionId);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to download PDF report."
      );
    }
  };

  // SHAP AND LIME
  const renderExplanation = (title, items, type) => (
    <div className="patient-explanation">
      <h3>{title}</h3>

      {!Array.isArray(items) || items.length === 0 ? (
        <p>Explanation is not available for this prediction.</p>
      ) : (
        <ul>
          {items.map((item, index) => (
            <li key={`${type}-${index}`}>
              <strong>{item.feature || "Feature"}:</strong>{" "}
              {type === "shap"
                ? `SHAP value: ${item.shap_value ?? "N/A"} · Importance: ${item.importance ?? "N/A"}`
                : `Weight: ${item.weight ?? "N/A"}`}
            </li>
          ))}
        </ul>
      )}
    </div>
  );

  return (
    <div className="patient-layout">

      {sidebarOpen && (
        <div
          className="patient-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* SIDEBAR */}
      <aside className={`patient-sidebar ${sidebarOpen ? "open" : ""}`}>

        <div className="patient-brand">
          <div className="patient-brand-icon">
            <HeartPulse />
          </div>

          <div>
            <h2>DigiHealth</h2>
            <span>PATIENT PORTAL</span>
          </div>

          <button
            type="button"
            className="patient-close"
            onClick={() => setSidebarOpen(false)}
          >
            <X />
          </button>
        </div>

        <span className="patient-menu-label">MY HEALTH</span>

        <nav className="patient-navigation">
          {menu.map((item) => (
            <button
              type="button"
              key={item.name}
              className={activeTab === item.name ? "active" : ""}
              onClick={() => changeTab(item.name)}
            >
              <item.icon size={19} />
              {item.name}
            </button>
          ))}
        </nav>

        <div className="patient-sidebar-bottom">

          <div className="patient-privacy">
            <ShieldCheck size={22} />
            <div>
              <strong>Your data is private</strong>
              <small>Secure health information</small>
            </div>
          </div>

          <button
            type="button"
            className="patient-logout"
            onClick={handleLogout}
          >
            <LogOut size={19} />
            Logout
          </button>

        </div>
      </aside>

      {/* MAIN */}
      <main className="patient-main">

        <header className="patient-topbar">

          <button
            type="button"
            className="patient-mobile-menu"
            onClick={() => setSidebarOpen(true)}
          >
            <Menu />
          </button>

          <div>
            <span>YOUR PERSONAL HEALTH SPACE</span>
            <h2>{activeTab}</h2>
          </div>

          <div className="patient-top-user">
            <div className="patient-avatar">
              {(user?.full_name || "P").charAt(0).toUpperCase()}
            </div>

            <div>
              <strong>{user?.full_name || "Patient"}</strong>
              <small>Patient Account</small>
            </div>
          </div>

        </header>

        <div className="patient-content">

          {/* OVERVIEW */}
          {activeTab === "Overview" && (
            <>
              <section className="patient-welcome">
                <div>
                  <span>WELCOME TO DigiHEALTH</span>

                  <h1>
                    Hello, {user?.full_name?.split(" ")[0] || "there"}!
                  </h1>

                  <p>
                    Your health journey starts with informed decisions.
                    Explore your AI-assisted health assessment tools below.
                  </p>
                </div>

                <div className="patient-welcome-icon">
                  <HeartPulse size={75} />
                </div>
              </section>

              {error && <div className="patient-error">{error}</div>}

              <div className="patient-section-title">
                <div>
                  <h2>Health Assessment</h2>
                  <p>Choose a disease category to begin a prediction</p>
                </div>
              </div>

              <section className="patient-disease-grid">
                {diseases.map((disease) => (
                  <article
                    className="patient-disease-card"
                    key={disease.key}
                  >
                    <div className={`patient-disease-icon ${disease.color}`}>
                      <HeartPulse size={25} />
                    </div>

                    <span className="patient-disease-tag">
                      AI HEALTH ASSESSMENT
                    </span>

                    <h3>{disease.name}</h3>
                    <p>{disease.desc}</p>

                    <button
                      type="button"
                      onClick={() => {
                        changeTab("New Prediction");
                        selectDisease(disease);
                      }}
                    >
                      Start Assessment
                      <ArrowRight size={16} />
                    </button>
                  </article>
                ))}
              </section>

              <section className="patient-info-grid">
                <div className="patient-info-card">
                  <div className="patient-info-icon">
                    <FileText />
                  </div>
                  <h3>Download Medical Report</h3>
                  <p>
                    Download a PDF report containing your prediction,
                    submitted parameters and available AI explanations.
                  </p>
                </div>

                <div className="patient-info-card">
                  <div className="patient-info-icon">
                    <Stethoscope />
                  </div>
                  <h3>Understand Your Results</h3>
                  <p>
                    Explore SHAP and LIME explanations to understand
                    which model features influenced your result.
                  </p>
                </div>
              </section>
            </>
          )}

          {/* NEW PREDICTION */}
          {activeTab === "New Prediction" && (
            <section className="patient-panel">

              {!selectedDisease ? (
                <>
                  <h2>Choose Your Assessment</h2>
                  <p>Select a disease to load its actual model input fields.</p>

                  <div className="patient-prediction-options">
                    {diseases.map((disease) => (
                      <div className="patient-option" key={disease.key}>
                        <div className={`patient-disease-icon ${disease.color}`}>
                          <HeartPulse />
                        </div>

                        <div>
                          <strong>{disease.name}</strong>
                          <small>{disease.desc}</small>
                        </div>

                        <button
                          type="button"
                          className="patient-secondary-btn"
                          onClick={() => selectDisease(disease)}
                        >
                          Select
                          <ArrowRight size={14} />
                        </button>
                      </div>
                    ))}
                  </div>
                </>
              ) : (
                <>
                  <button
                    type="button"
                    className="patient-secondary-btn"
                    onClick={resetPrediction}
                  >
                    <ChevronLeft size={15} />
                    Change Disease
                  </button>

                  <h2 style={{ marginTop: 18 }}>
                    {selectedDisease.name} Assessment
                  </h2>

                  <p>
                    Enter the health parameters required by{" "}
                    {schema?.model_name || "the AI model"}.
                  </p>

                  {schemaLoading ? (
                    <div className="patient-loading">
                      <RefreshCw size={17} />
                      Loading model input fields...
                    </div>
                  ) : schema ? (
                    <form onSubmit={handlePrediction}>

                      <div className="patient-upload-section">
                        <div className="patient-upload-heading">
                          <div>
                            <h3>
                              <FileText size={19} />
                              Upload Medical Report
                            </h3>
                            <p>
                              Upload your laboratory report to automatically
                              fill matching assessment parameters.
                            </p>
                          </div>
                        </div>

                        <div className="patient-upload-controls">
                          <input
                            type="file"
                            accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
                            onChange={handleFileChange}
                            disabled={extractionLoading || predictionLoading}
                          />

                          <button
                            type="button"
                            className="patient-primary-btn"
                            onClick={handleReportExtraction}
                            disabled={
                              !selectedFile ||
                              extractionLoading ||
                              predictionLoading
                            }
                          >
                            {extractionLoading
                              ? "Extracting Values..."
                              : "Upload & Extract Values"}
                          </button>
                        </div>

                        {selectedFile && (
                          <p className="patient-upload-file">
                            Selected file: <strong>{selectedFile.name}</strong>
                          </p>
                        )}

                        {extractionMessage && (
                          <div className="patient-extraction-success">
                            <strong>{extractionMessage}</strong>

                            {extractionResult && (
                              <p>
                                Extracted: {extractionResult.extracted_count} of{" "}
                                {extractionResult.total_features} model parameters.
                              </p>
                            )}
                          </div>
                        )}

                        {extractionResult?.missing_features?.length > 0 && (
                          <div className="patient-extraction-missing">
                            <strong>Values not detected:</strong>
                            <p>
                              {extractionResult.missing_features
                                .map(formatLabel)
                                .join(", ")}
                            </p>
                            <small>
                              Enter these missing values manually using your medical report.
                            </small>
                          </div>
                        )}

                        <p className="patient-upload-note">
                          Verify all extracted values before generating a prediction.
                          OCR may misread numbers or medical terms.
                        </p>
                      </div>

                      <div className="patient-form-grid">
                        {schema.features.map((feature) => {
                          const featureName = getFeatureName(feature);

                          const info = getParameterInfo(
                            selectedDisease.key,
                            featureName
                          );

                          return (
                            <div
                              className="patient-form-field"
                              key={featureName}
                            >
                              <label htmlFor={`feature-${featureName}`}>
                                {info.label}
                              </label>

                              <input
                                id={`feature-${featureName}`}
                                type="text"
                                inputMode="decimal"
                                value={formValues[featureName] ?? ""}
                                onChange={(event) =>
                                  handleInputChange(
                                    featureName,
                                    event.target.value
                                  )
                                }
                                placeholder={info.placeholder}
                                required
                              />

                              {info.range && (
                                <small className="parameter-reference">
                                  {info.range}
                                </small>
                              )}

                              {info.unit && (
                                <small className="parameter-unit">
                                  Unit: {info.unit}
                                </small>
                              )}
                            </div>
                          );
                        })}
                      </div>

                      <p style={{ marginTop: 16 }}>
                        Enter the required health parameters to generate your assessment.
                        Verify extracted values against your medical report before submitting.
                      </p>

                      <button
                        type="submit"
                        className="patient-primary-btn"
                        disabled={predictionLoading || extractionLoading}
                        style={{ marginTop: 20 }}
                      >
                        {predictionLoading
                          ? "Generating Prediction..."
                          : "Generate AI Prediction"}
                      </button>

                    </form>
                  ) : null}
                </>
              )}

              {error && <div className="patient-error">{error}</div>}

              {predictionResult && (
                <div className="patient-result-card">
                  {(() => {
                    const friendly =
                      getPatientFriendlyResult(predictionResult);

                    return (
                      <>
                        <h3>Your Health Assessment Result</h3>

                        <div
                          className={`patient-friendly-result ${
                            friendly.positive === null
                              ? "result-unknown"
                              : friendly.positive
                              ? "result-positive"
                              : "result-negative"
                          }`}
                        >
                          <div className="patient-result-icon">
                            {friendly.positive === false
                              ? "✓"
                              : friendly.positive === true
                              ? "!"
                              : "?"}
                          </div>

                          <h2>{friendly.title}</h2>
                          <p>{friendly.explanation}</p>
                        </div>

                        <div className="patient-data-list">
                          <div className="patient-data-row">
                            <span>Disease</span>
                            <strong>{formatLabel(predictionResult.disease)}</strong>
                          </div>

                          <div className="patient-data-row">
                            <span>AI Model</span>
                            <strong>{predictionResult.model_name}</strong>
                          </div>

                          <div className="patient-data-row">
                            <span>Model Positive-Class Probability</span>
                            <strong>
                              {formatProbability(predictionResult.risk_probability)}
                            </strong>
                          </div>

                          <div className="patient-data-row">
                            <span>Prediction ID</span>
                            <strong>#{predictionResult.id}</strong>
                          </div>
                        </div>

                        <p>{predictionResult.message}</p>

                        {renderExplanation(
                          "SHAP Explanation",
                          predictionResult.shap_explanation,
                          "shap"
                        )}

                        {renderExplanation(
                          "LIME Explanation",
                          predictionResult.lime_explanation,
                          "lime"
                        )}

                        <button
                          type="button"
                          className="patient-primary-btn"
                          style={{ marginTop: 18 }}
                          onClick={() =>
                            handleDownloadReport(predictionResult.id)
                          }
                        >
                          <Download size={15} />
                          Download PDF Report
                        </button>

                        <p className="patient-upload-note">
                          This is an AI-generated prediction, not a medical diagnosis.
                          Please consult a qualified healthcare professional.
                        </p>
                      </>
                    );
                  })()}
                </div>
              )}
            </section>
          )}

          {/* PREDICTION HISTORY */}
          {activeTab === "Prediction History" && (
            <section className="patient-panel">
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: 12
                }}
              >
                <div>
                  <h2>Prediction History</h2>
                  <p>Your saved prediction records</p>
                </div>

                <button
                  type="button"
                  className="patient-secondary-btn"
                  onClick={loadHistory}
                  disabled={historyLoading}
                >
                  <RefreshCw size={14} />
                  Refresh
                </button>
              </div>

              {error && <div className="patient-error">{error}</div>}

              {historyLoading ? (
                <div className="patient-loading">Loading history...</div>
              ) : history.length === 0 ? (
                <div className="patient-empty-state">
                  <History size={40} />
                  <h2>No Predictions Yet</h2>
                  <p>Your completed assessments will appear here.</p>
                </div>
              ) : (
                <div style={{ marginTop: 20 }}>
                  {history.map((record) => (
                    <div className="patient-history-item" key={record.id}>
                      <div>
                        <strong>{formatLabel(record.disease)}</strong>

                        <small>
                          {record.prediction_label} ·{" "}
                          {record.created_at
                            ? new Date(record.created_at).toLocaleString()
                            : "Date unavailable"}
                        </small>

                        <small>
                          Risk probability:{" "}
                          {formatProbability(record.risk_probability)}
                        </small>
                      </div>

                      <div
                        style={{
                          display: "flex",
                          gap: 8,
                          flexWrap: "wrap"
                        }}
                      >
                        <button
                          type="button"
                          className="patient-secondary-btn"
                          onClick={() => openPredictionDetail(record.id)}
                        >
                          View
                        </button>

                        <button
                          type="button"
                          className="patient-primary-btn"
                          onClick={() => handleDownloadReport(record.id)}
                        >
                          <Download size={14} />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {detailLoading && (
                <div className="patient-loading">
                  Loading prediction details...
                </div>
              )}

              {selectedDetail && (
                <div className="patient-result-card">
                  <h3>Prediction Details #{selectedDetail.id}</h3>

                  <div className="patient-data-list">
                    <div className="patient-data-row">
                      <span>Disease</span>
                      <strong>{selectedDetail.disease}</strong>
                    </div>

                    <div className="patient-data-row">
                      <span>Result</span>
                      <strong>{selectedDetail.prediction_label}</strong>
                    </div>

                    <div className="patient-data-row">
                      <span>Model</span>
                      <strong>{selectedDetail.model_name}</strong>
                    </div>
                  </div>

                  <h3 style={{ marginTop: 18 }}>
                    Submitted Parameters
                  </h3>

                  {Object.entries(selectedDetail.input_data || {}).map(
                    ([key, value]) => (
                      <div className="patient-data-row" key={key}>
                        <span>{formatLabel(key)}</span>
                        <strong>{String(value)}</strong>
                      </div>
                    )
                  )}

                  {renderExplanation(
                    "SHAP Explanation",
                    selectedDetail.shap_explanation,
                    "shap"
                  )}

                  {renderExplanation(
                    "LIME Explanation",
                    selectedDetail.lime_explanation,
                    "lime"
                  )}

                  <button
                    type="button"
                    className="patient-secondary-btn"
                    style={{ marginTop: 15 }}
                    onClick={() => setSelectedDetail(null)}
                  >
                    Close Details
                  </button>
                </div>
              )}
            </section>
          )}

          {/* MY PROFILE */}
          {activeTab === "My Profile" && (
            <section className="patient-panel patient-profile-edit">

              <div className="profile-header">
                <div className="patient-avatar large">
                  {(user?.full_name || "P").charAt(0).toUpperCase()}
                </div>

                <div>
                  <h2>My Profile</h2>
                  <p>Manage your personal information</p>

                  <span className="profile-account-type">
                    <ShieldCheck size={14} />
                    Patient Account
                  </span>
                </div>
              </div>

              {profileSuccess && (
                <div className="profile-success">
                  {profileSuccess}
                </div>
              )}

              {profileError && (
                <div className="patient-error">
                  {profileError}
                </div>
              )}

              {/* NO FORM ELEMENT HERE */}
              <div className="profile-form-grid">

                <div className="patient-form-field">
                  <label htmlFor="profile-name">Full Name</label>
                  <input
                    id="profile-name"
                    type="text"
                    value={profileForm.full_name}
                    onChange={(event) =>
                      handleProfileChange("full_name", event.target.value)
                    }
                    placeholder="Enter your full name"
                    disabled={!profileEditing || profileLoading}
                  />
                </div>

                <div className="patient-form-field">
                  <label htmlFor="profile-email">Email Address</label>
                  <input
                    id="profile-email"
                    type="email"
                    value={user?.email || ""}
                    disabled
                  />
                  <small>Email address cannot be changed here.</small>
                </div>

                <div className="patient-form-field">
                  <label htmlFor="profile-dob">Date of Birth</label>
                  <input
                    id="profile-dob"
                    type="date"
                    value={profileForm.date_of_birth}
                    max={new Date().toISOString().split("T")[0]}
                    onChange={(event) =>
                      handleProfileChange(
                        "date_of_birth",
                        event.target.value
                      )
                    }
                    disabled={!profileEditing || profileLoading}
                  />
                </div>

                <div className="patient-form-field">
                  <label htmlFor="profile-age">Age</label>
                  <input
                    id="profile-age"
                    type="text"
                    value={
                      profileForm.date_of_birth
                        ? `${calculateAge(profileForm.date_of_birth)} years`
                        : "Enter date of birth"
                    }
                    disabled
                  />
                  <small>
                    Age is automatically calculated using your date of birth.
                  </small>
                </div>

                <div className="patient-form-field">
                  <label htmlFor="profile-phone">Mobile Number</label>
                  <input
                    id="profile-phone"
                    type="tel"
                    value={profileForm.phone}
                    onChange={(event) =>
                      handleProfileChange("phone", event.target.value)
                    }
                    placeholder="Enter mobile number"
                    disabled={!profileEditing || profileLoading}
                  />
                </div>

              </div>

              {/* PROFILE BUTTONS */}
              <div className="profile-action-buttons">

                {!profileEditing ? (
                  <button
                    type="button"
                    className="patient-primary-btn"
                    onClick={handleProfileEdit}
                    disabled={!user}
                  >
                    <UserRound size={16} />
                    Edit Profile
                  </button>
                ) : (
                  <>
                    <button
                      type="button"
                      className="patient-primary-btn"
                      onClick={handleProfileSave}
                      disabled={profileLoading}
                    >
                      {profileLoading
                        ? "Saving Changes..."
                        : "Save Changes"}
                    </button>

                    <button
                      type="button"
                      className="patient-secondary-btn"
                      onClick={handleProfileCancel}
                      disabled={profileLoading}
                    >
                      Cancel
                    </button>
                  </>
                )}

              </div>

              <div className="profile-security-note">
                <ShieldCheck size={19} />
                <p>
                  Your personal information is securely stored.
                  Your date of birth is used to calculate your age automatically.
                </p>
              </div>

            </section>
          )}

          <footer className="patient-footer">
            DigiHealth · Explainable AI-Based Disease Prediction

            <p>
              This platform provides AI-assisted risk assessment and is
              not a substitute for professional medical advice.
            </p>
          </footer>

        </div>
      </main>
    </div>
  );
}
