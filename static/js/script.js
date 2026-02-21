// DOM Elements
const fileInput = document.getElementById('fileInput');
const uploadBox = document.getElementById('uploadBox');
const previewSection = document.getElementById('previewSection');
const imagePreview = document.getElementById('imagePreview');
const analyzeBtn = document.getElementById('analyzeBtn');
const loading = document.getElementById('loading');
const resultsSection = document.getElementById('resultsSection');

let selectedFile = null;

// File input change handler
fileInput.addEventListener('change', handleFileSelect);

// Drag and drop handlers
uploadBox.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadBox.classList.add('dragover');
});

uploadBox.addEventListener('dragleave', () => {
    uploadBox.classList.remove('dragover');
});

uploadBox.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadBox.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
});

// Click to upload
uploadBox.addEventListener('click', () => {
    fileInput.click();
});

// Analyze button handler
analyzeBtn.addEventListener('click', analyzeImage);

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

function handleFile(file) {
    // Validate file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png'];
    if (!validTypes.includes(file.type)) {
        alert('Please upload a valid image file (JPG, JPEG, or PNG)');
        return;
    }
    
    // Validate file size (16MB max)
    if (file.size > 16 * 1024 * 1024) {
        alert('File size must be less than 16MB');
        return;
    }
    
    selectedFile = file;
    
    // Preview image
    const reader = new FileReader();
    reader.onload = (e) => {
        imagePreview.src = e.target.result;
        uploadBox.style.display = 'none';
        previewSection.style.display = 'block';
        resultsSection.style.display = 'none';
    };
    reader.readAsDataURL(file);
}

async function analyzeImage() {
    if (!selectedFile) {
        alert('Please select an image first');
        return;
    }
    
    // Show loading
    previewSection.style.display = 'none';
    loading.style.display = 'block';
    resultsSection.style.display = 'none';
    
    // Create form data
    const formData = new FormData();
    formData.append('file', selectedFile);
    
    try {
        // Send request to backend
        const response = await fetch('/predict', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error('Prediction failed');
        }
        
        const data = await response.json();
        
        if (data.success) {
            displayResults(data);
        } else {
            throw new Error(data.error || 'Unknown error occurred');
        }
    } catch (error) {
        alert('Error analyzing image: ' + error.message);
        loading.style.display = 'none';
        previewSection.style.display = 'block';
    }
}

function displayResults(data) {
    // Hide loading
    loading.style.display = 'none';
    
    // Show results
    resultsSection.style.display = 'block';
    
    // Display analyzed image
    document.getElementById('resultImage').src = data.image_url;
    
    // Display primary result
    const topPrediction = data.top_prediction;
    document.getElementById('diseaseName').textContent = formatDiseaseName(topPrediction.disease);
    document.getElementById('confidenceText').textContent = `Confidence: ${topPrediction.confidence}`;
    
    // Animate confidence bar
    const confidenceFill = document.getElementById('confidenceFill');
    setTimeout(() => {
        confidenceFill.style.width = topPrediction.confidence;
    }, 100);
    
    // Display disease information
    const info = topPrediction.info;
    const descriptionHtml = `
        <p><strong>Plant:</strong> ${info.plant || 'N/A'}</p>
        <p><strong>Disease:</strong> ${info.disease || 'N/A'}</p>
        <p>${info.description}</p>
    `;
    document.getElementById('diseaseDescription').innerHTML = descriptionHtml;
    
    if (info.recommendation) {
        document.getElementById('diseaseRecommendation').innerHTML = `
            <p><strong>Recommendation:</strong> ${info.recommendation}</p>
        `;
    }
    
    // Display alternative predictions
    if (data.predictions.length > 1) {
        const alternativesHtml = data.predictions.slice(1).map(pred => `
            <div class="alt-prediction">
                <span class="alt-disease">${formatDiseaseName(pred.disease)}</span>
                <span class="alt-confidence">${pred.confidence}</span>
            </div>
        `).join('');
        document.getElementById('alternativePredictions').innerHTML = alternativesHtml;
    }
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function formatDiseaseName(name) {
    // Convert underscores to spaces and capitalize
    return name.split('___').map(part => 
        part.split('_').map(word => 
            word.charAt(0).toUpperCase() + word.slice(1)
        ).join(' ')
    ).join(' - ');
}

function resetUpload() {
    selectedFile = null;
    fileInput.value = '';
    uploadBox.style.display = 'block';
    previewSection.style.display = 'none';
    loading.style.display = 'none';
    resultsSection.style.display = 'none';
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}
