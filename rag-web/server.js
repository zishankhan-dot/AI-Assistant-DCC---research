const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const bodyParser = require('body-parser');
const { spawn } = require('child_process');
const path = require('path');

const app = express();
const PORT = 5000;

// Middleware
app.use(cors());
app.use(bodyParser.json());

// MongoDB connection
mongoose.connect('mongodb://localhost:27017/RAG', {
  useNewUrlParser: true,
  useUnifiedTopology: true
}).then(() => console.log('MongoDB connected'))
  .catch(err => console.log(err));

// Schema for queries
const querySchema = new mongoose.Schema({
  query: String,
  summary: String,
  details: String,
  timestamp: { type: Date, default: Date.now }
});

const Query = mongoose.model('Query', querySchema);

// Endpoint to handle query
app.post('/api/query', async (req, res) => {
  const { query } = req.body;
  console.log('Received query:', query);

  // Run Python script
  const pythonProcess = spawn('python', [path.join(__dirname, '..', 'rag.py'), query], {
    cwd: path.join(__dirname, '..')
  });
  console.log('Spawned python process');

  let output = '';
  let stderr = '';
  pythonProcess.stdout.on('data', (data) => {
    output += data.toString();
  });

  pythonProcess.stderr.on('data', (data) => {
    stderr += data.toString();
    console.error(`stderr: ${data}`);
  });

  pythonProcess.on('close', async (code) => {
    if (code !== 0) {
      console.log('Python process failed with code', code);
      console.log('Output:', output);
      console.log('Stderr:', stderr);
      return res.status(500).json({ error: 'Error running RAG model', output, stderr });
    }

    // Parse the output
    // Assuming output is "Rag Model Response: \nSUMMARY:\n[summary]\n\nDETAILS:\n[details]"
    const lines = output.split('\n');
    let summary = '';
    let details = '';
    let inSummary = false;
    let inDetails = false;

    for (let line of lines) {
      if (line.startsWith('SUMMARY:')) {
        inSummary = true;
        inDetails = false;
        summary = line.substring(8).trim();
      } else if (line.startsWith('DETAILS:')) {
        inDetails = true;
        inSummary = false;
      } else if (inSummary) {
        summary += ' ' + line.trim();
      } else if (inDetails) {
        details += line + '\n';
      }
    }

    // Save to DB
    const newQuery = new Query({ query, summary, details });
    await newQuery.save();

    res.json({ summary, details });
  });
});

// Get all queries
app.get('/api/queries', async (req, res) => {
  const queries = await Query.find().sort({ timestamp: -1 });
  res.json(queries);
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});