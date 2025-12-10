const express = require("express");
const router = express.Router();
const db = require("../db");

// GET all blotter records
router.get("/", async (req, res) => {
  try {
    const [rows] = await db.query("SELECT * FROM blotter_records ORDER BY id DESC");
    res.json(rows);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});
// Update record
router.put("/:id", async (req, res) => {
  const { id } = req.params;
  const { incident_type, location, date, time, description } = req.body;
  try {
    await db.query(
      "UPDATE blotter_records SET incident_type=?, location=?, date=?, time=?, description=? WHERE id=?",
      [incident_type, location, date, time, description, id]
    );
    res.json({ message: "Record updated" });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Delete record
router.delete("/:id", async (req, res) => {
  const { id } = req.params;
  try {
    await db.query("DELETE FROM blotter_records WHERE id=?", [id]);
    res.json({ message: "Record deleted" });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});


// ADD record
router.post("/", async (req, res) => {
  const { incident_type, location, date, time, description } = req.body; // add description

  try {
    const [result] = await db.query(
      "INSERT INTO blotter_records (incident_type, location, date, time, description) VALUES (?, ?, ?, ?, ?)",
      [incident_type, location, date, time, description] // include description here
    );

    res.json({ message: "Record added", id: result.insertId });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});


module.exports = router;
