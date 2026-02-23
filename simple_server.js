const express = require('express');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;

// Serve static files
app.use(express.static('.'));

// Main routes
app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'index.html'));
});

app.get('/demo', (req, res) => {
    res.sendFile(path.join(__dirname, 'demo.html'));
});

app.get('/crm', (req, res) => {
    res.sendFile(path.join(__dirname, 'crm.html'));
});

// Start server
app.listen(PORT, () => {
    console.log(`BookFlow website running at http://localhost:${PORT}`);
    console.log('Available pages:');
    console.log(`  - Main site: http://localhost:${PORT}/`);
    console.log(`  - Demo: http://localhost:${PORT}/demo`);
    console.log(`  - CRM: http://localhost:${PORT}/crm`);
});