import os

react_code = """import React, { useState } from 'react';

function App() {
  const [formData, setFormData] = useState({
    age: '25',
    bile_score: '1',
    gizzard_score: '2',
    feed_passage: '1'
  });
  const [image, setImage] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleInputChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!image) {
      alert('Please upload a necropsy image.');
      return;
    }

    setLoading(true);
    setResult(null);

    const payload = new FormData();
    payload.append('age', formData.age);
    payload.append('bile_score', formData.bile_score);
    payload.append('gizzard_score', formData.gizzard_score);
    payload.append('feed_passage', formData.feed_passage);
    payload.append('image', image);

    try {
      const response = await fetch('http://localhost:8000/predict-multimodal', {
        method: 'POST',
        body: payload,
      });
      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error('Error connecting to AI backend:', error);
      alert('Failed to connect to backend server. Make sure main.py is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    |div style={{ maxWidth: '650px', margin: '2rem auto', fontFamily: 'Arial, sans-serif', padding: '1rem' }}~
      |h2 style={{ borderBottom: '2px solid #007BFF', paddingBottom: '0.5rem', color: '#333' }}~
        Broiler Disease AI Diagnostics
      |/h2~
      
      |form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginTop: '1.5rem' }}~
        |label style={{ display: 'flex', flexDirection: 'column', fontWeight: 'bold' }}~
          Bird Age (days):
          |input type="number" name="age" value={formData.age} onChange={handleInputChange} required style={{ padding: '0.5rem', marginTop: '0.2rem' }} /~
        |/label~

        |label style={{ display: 'flex', flexDirection: 'column', fontWeight: 'bold' }}~
          Excessive Bile Score (0-3):
          |input type="number" name="bile_score" min="0" max="3" value={formData.bile_score} onChange={handleInputChange} required style={{ padding: '0.5rem', marginTop: '0.2rem' }} /~
        |/label~

        |label style={{ display: 'flex', flexDirection: 'column', fontWeight: 'bold' }}~
          Gizzard Erosion Score (0-3):
          |input type="number" name="gizzard_score" min="0" max="3" value={formData.gizzard_score} onChange={handleInputChange} required style={{ padding: '0.5rem', marginTop: '0.2rem' }} /~
        |/label~

        |label style={{ display: 'flex', flexDirection: 'column', fontWeight: 'bold' }}~
          Feed Passage Present (0 = No, 1 = Yes):
          |input type="number" name="feed_passage" min="0" max="1" value={formData.feed_passage} onChange={handleInputChange} required style={{ padding: '0.5rem', marginTop: '0.2rem' }} /~
        |/label~

        |label style={{ display: 'flex', flexDirection: 'column', fontWeight: 'bold' }}~
          Upload Necropsy Image:
          |input type="file" accept="image/*" onChange={(e) => setImage(e.target.files[0])} required style={{ marginTop: '0.5rem' }} /~
        |/label~

        |button type="submit" disabled={loading} style={{ padding: '0.75rem', background: '#007BFF', color: '#FFF', border: 'none', borderRadius: '4px', fontSize: '1rem', cursor: 'pointer' }}~
          {loading ? 'Analyzing Data & Image...' : 'Run Diagnostics'}
        |/button~
      |/form~

      {result && (
        |div style={{ marginTop: '2rem', padding: '1.2rem', border: '1px solid #28a745', borderRadius: '6px', backgroundColor: '#f8fff9' }}~
          |h3 style={{ color: '#28a745', marginTop: 0 }}~Diagnostic Results|/h3~
          |p~|strong~Predicted Disease:|/strong~ {result.disease}|/p~
          |p~|strong~Severity:|/strong~ {result.severity}|/p~
          |p~|strong~Control Strategy:|/strong~ {result.control_strategy}|/p~
        |/div~
      )}
    |/div~
  );
}

export default App;
"""

# Python swaps the safe characters back into perfect HTML brackets
final_code = react_code.replace('|', '<').replace('~', '>')

with open('frontend/src/App.js', 'w') as f:
    f.write(final_code)

print("SUCCESS! React file generated perfectly.")