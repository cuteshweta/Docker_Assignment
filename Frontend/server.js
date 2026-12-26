
const express = require("express");
const path = require("path");

const app = express();
const PORT = 3000;

// Flask backend API
const FLASK_API_URL =process.env.FLASK_API_URL || "http://backend:5000/api/submit";

// Middleware
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Frontend template directory
const templatePath = path.join(__dirname, "templates");

// Serve frontend files
app.use(express.static(templatePath));

// Homepage
app.get("/", (req, res) => {
    res.sendFile(path.join(templatePath, "index.html"));
});

// Submit student data to Flask
app.post("/submit", async (req, res) => {
    try {
        const studentData = {
            name: req.body.name,
            email: req.body.email,
            course: req.body.course
        };

        const flaskResponse = await fetch(FLASK_API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(studentData)
        });

        const responseData = await flaskResponse.json();

        return res.status(flaskResponse.status).json(responseData);

    } catch (error) {
        console.error("Flask connection error:", error.message);

        return res.status(502).json({
            success: false,
            error: "Unable to connect to Flask backend",
            details: error.message
        });
    }
});

// Start Express server
app.listen(PORT, () => {
    console.log(`Frontend running at http://localhost:${PORT}`);
});
