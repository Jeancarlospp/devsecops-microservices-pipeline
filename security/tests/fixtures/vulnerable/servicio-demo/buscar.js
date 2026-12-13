const express = require("express");
const db = require("./db");

const router = express.Router();

router.get("/productos/buscar", async (req, res) => {
  const filas = await db.query("SELECT * FROM productos WHERE nombre = '" + req.query.nombre + "'");
  res.json(filas);
});

module.exports = router;
