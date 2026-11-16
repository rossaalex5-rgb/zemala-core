const http = require('http');
const { exec } = require('child_process');
const crypto = require('crypto');

const PORT = 8080;
const API_KEY = "AQ.Ab8RN6Ji8Rrb5mLs1jdptTR40viKrXxJuV5-OIqKcQDPromrdQ";

const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.headers['authorization'] === `Bearer ${API_KEY}`) {
        let body = '';
        req.on('data', chunk => { body += chunk.toString(); });
        req.on('end', () => {
            try {
                const payload = JSON.parse(body);
                console.log(`[ZEMALA-BRIDGE] Impuls empfangen: ${payload.action}`);
                
                // Hier wird der lokale Vollzug (z.B. verify.sh oder lock_emit.sh) getriggert
                exec(`bash ~/scripts/lock_emit.sh API_TRIGGER ${payload.action}`, (error, stdout, stderr) => {
                    res.writeHead(200, {'Content-Type': 'application/json'});
                    res.end(JSON.stringify({ status: "versiegelt", output: stdout.trim() }));
                });
            } catch (e) {
                res.writeHead(400);
                res.end("Ungültige Daten-Kapsel");
            }
        });
    } else {
        res.writeHead(401);
        res.end("Zugriff verweigert: Rotes Gate");
    }
});

server.listen(PORT, () => {
    console.log(`=== ZEMALA BRIDGE V210.0 AKTIV ===`);
    console.log(`Laufe auf Port ${PORT} via Snapdragon 888`);
});
