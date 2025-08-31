const express = require('express');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;

// Serve static files from the dist directory
app.use(express.static(path.join(__dirname, 'dist')));

// Serve images specifically
app.use('/images', express.static(path.join(__dirname, 'dist', 'images')));

// Serve manifest.json
app.use('/manifest.json', express.static(path.join(__dirname, 'dist', 'manifest.json')));

// Serve service-worker.js
app.use('/service-worker.js', express.static(path.join(__dirname, 'dist', 'service-worker.js')));

// Handle all routes by serving index.html (for client-side routing)
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'dist', 'index.html'));
});

app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});