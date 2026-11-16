#!/usr/bin/env node
const express = require('express');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const { exec } = require('child_process');

const PORT = 3000;
const CLOUDROOT = path.join(process.env.HOME, 'Zemala_System');
const SECRET = process.env.ZEMALAWEBHOOKSECRET;
const WATCHDIR = path.join(CLOUDROOT, '00IFRGATEKEEPER');
const PROCESSEDDIR = path.join(WATCHDIR, 'processed');
const EVENTLOG = path.join(CLOUDROOT, '04EVENTLOG', 'events.jsonl');
const LASTACTION = path.join(CLOUDROOT, 'LAST_ACTION.md');
const TOKENLOCK = path.join(WATCHDIR, 'token.lock');

if (!SECRET) { console.error('FEHLER: ZEMALAWEBHOOKSECRET fehlt!'); process.exit(2); }

const app = express();
app.use(express.json());

app.post('/zemala/trigger', (req, res) => {
    const ts = req.header('X-Zemala-Ts') || '';
    const sig = req.header('X-Zemala-Sig') || '';
    const payloadJson = JSON.stringify(req.body);
    
    // HMAC Check
    const expected = crypto.createHmac('sha256', SECRET).update(ts + payloadJson).digest('base64');
    if (sig !== expected) return res.status(401).send('Invalid Signature');

    // Token Lock Check
    if (!fs.existsSync(TOKENLOCK)) return res.status(423).send('No Token Lock');

    // Datei schreiben
    const fname = `trigger-${Date.now()}.ztask`;
    fs.writeFileSync(path.join(PROCESSEDDIR, fname), payloadJson);
    
    // Benachrichtigung
    exec(`termux-notification --title "Zemala Gold" --content "Task empfangen: ${fname}"`);
    exec('termux-vibrate -d 150');
    
    res.status(200).send('OK');
});

app.listen(PORT, '127.0.0.1', () => {
    console.log(`Zemala-Ohr aktiv auf Port ${PORT}`);
});
