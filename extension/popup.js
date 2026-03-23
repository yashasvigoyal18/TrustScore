document.getElementById('analyzeBtn').addEventListener('click', async () => {
    const text = document.getElementById('reviewText').value.trim();
    if (!text) return;

    const btn = document.getElementById('analyzeBtn');
    const resultDiv = document.getElementById('result');
    
    btn.textContent = "Analyzing...";
    btn.disabled = true;

    try {
        const response = await fetch('http://127.0.0.1:5000/analyze_review', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ review_text: text, rating: 5, reviewer_id: 'extension_user' })
        });

        if (!response.ok) throw new Error('API Error');
        const data = await response.json();

        resultDiv.style.display = 'block';
        
        const resPrediction = document.getElementById('resPrediction');
        const resScore = document.getElementById('resScore');
        const resAI = document.getElementById('resAI');
        const resEmotion = document.getElementById('resEmotion');

        resPrediction.textContent = data.prediction;
        resPrediction.className = data.prediction === "Genuine Review" ? "metric-value success" : "metric-value danger";
        
        resScore.textContent = `${data.trust_score}%`;
        resScore.className = data.trust_score > 70 ? "metric-value success" : (data.trust_score > 40 ? "metric-value warning" : "metric-value danger");

        resAI.textContent = `${data.ai_generated_probability}%`;
        resAI.className = data.ai_generated_probability > 60 ? "metric-value danger" : "metric-value success";

        resEmotion.textContent = data.emotion;
        
    } catch (err) {
        alert("Error connecting to TrustScore API. Make sure the Flask server is running on http://127.0.0.1:5000");
    } finally {
        btn.textContent = "Analyze Review ⚡";
        btn.disabled = false;
    }
});
