// Feed via stdin to node in the installed Kuma container. No live requests.
const assert = require("node:assert/strict");
const net = require("node:net");
net.Socket.prototype.connect = function () { throw new Error("network forbidden"); };
const axios = require("axios");
const Webhook = require("./server/notification-providers/webhook");
const url = "https://apprise.local.theama.co/notify/apprise";
const template = '{"body":{{ msg | json }},"type":"{% if heartbeatJSON.status == 0 %}failure{% else %}success{% endif %}","format":"text"}';
const token = "Basic " + Buffer.from("kuma-alerts:synthetic").toString("base64");
const settings = { webhookURL: url, httpMethod: "post", webhookContentType: "custom",
    webhookCustomBody: template, webhookAdditionalHeaders: JSON.stringify({
        Authorization: token, "Content-Type": "application/json",
    }) };
async function run() {
    const sender = new Webhook();
    for (const state of [0, 1]) {
        const msg = 'TEST "only"\n' + state;
        let calls = 0;
        axios.post = async (uri, body, config) => {
            assert.equal(uri, url);
            assert.equal(config.headers.Authorization, token);
            assert.equal(config.headers["Content-Type"], "application/json");
            assert.deepEqual(JSON.parse(body), {body: msg, type: state ? "success" : "failure", format: "text"});
            console.log("redirects disabled", config.maxRedirects === 0);
            calls++;
            return { status: 200 };
        };
        await sender.send(settings, msg, {name: "Test", type: "http", url: "https://example.invalid"}, {status: state});
        assert.equal(calls, 1);
    }
    axios.post = async () => { throw {message: "partial", response: {status: 424}}; };
    await assert.rejects(sender.send(settings, "Test"), /424/);
    console.log("synthetic transitions and partial response passed");
}
run().catch(() => { console.error("webhook check failed"); process.exitCode = 1; });
