const express = require("express");
const router = express.Router();
const db = require("../db");

router.get("/summary", async (req, res) => {
    try {
        const [rows] = await db.query(
            "SELECT incident_type, COUNT(*) AS total FROM blotter_records GROUP BY incident_type"
        );
        res.json(rows);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

module.exports = router;