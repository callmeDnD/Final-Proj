require("dotenv").config({ path: __dirname + "/.env" });

const express = require("express");
const cors = require("cors");
const blotterRoutes = require("./routes/blotter");
const analyticsRoutes = require("./routes/analytics");

const app = express();

app.use(cors());
app.use(express.json());
app.use("/api/blotter", blotterRoutes);
app.use("/api/analytics", analyticsRoutes);

const PORT = process.env.PORT || 4000;
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});

const authRoutes = require("./routes/auth");

app.use("/api/auth", authRoutes);


const pool = require("./db"); // adjust path
pool.getConnection()
  .then(conn => {
	console.log("✅ MySQL Connected!");
	if (conn && typeof conn.release === "function") {
	  conn.release();
	}
  })
  .catch(err => {
	console.error("❌ MySQL connection error:", err);
  });