function element(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}
const render = {
  doctor(result, data) {
    result.append(element("h3", data.passed ? "Ready to demo" : "Setup issues found"));
    for (const finding of data.findings) result.append(element("p", finding));
  },
};

let worker;
let sequence = 0;
function runInBrowser(input) {
  if (!worker) worker = new Worker("demo-worker.js");
  const activeWorker = worker;
  const id = ++sequence;
  return new Promise((resolve, reject) => {
    function cleanup() {
      clearTimeout(timer);
      activeWorker.removeEventListener("message", receive);
      activeWorker.removeEventListener("error", fail);
    }
    function receive(event) {
      if (event.data.id !== id) return;
      cleanup();
      if (event.data.error) {
        reject(new Error(event.data.error));
      } else {
        resolve(event.data.result);
      }
    }
    function fail() {
      cleanup();
      activeWorker.terminate();
      worker = null;
      reject(new Error("Python could not load. Check your connection and try again."));
    }
    const timer = setTimeout(fail, 45000);
    activeWorker.addEventListener("message", receive);
    activeWorker.addEventListener("error", fail);
    activeWorker.postMessage({id, input});
  });
}

const workspace = document.querySelector(".workspace");
const form = workspace.querySelector("form[data-tool]");
const result = workspace.querySelector(".result");
const submit = form.querySelector("button[type=submit]");
const statusBadge = document.querySelector("#runtime-status");
let busy = false;

async function execute() {
  if (busy) return;
  busy = true;
  submit.disabled = true;
  statusBadge.textContent = sequence ? "Running" : "Starting Python";
  statusBadge.dataset.state = "busy";
  result.setAttribute("aria-busy", "true");
  result.textContent = sequence ? "Running the demo…" : "Starting Python in your browser…";
  try {
    const data = await runInBrowser(Object.fromEntries(new FormData(form)));
    result.replaceChildren();
    render[form.dataset.tool](result, data);
    statusBadge.textContent = "Ready";
    statusBadge.dataset.state = "ready";
  } catch (error) {
    result.textContent = error.message;
    statusBadge.textContent = "Check result";
    statusBadge.dataset.state = "error";
  } finally {
    result.setAttribute("aria-busy", "false");
    submit.disabled = false;
    busy = false;
  }
}

form.addEventListener("submit", event => {
  event.preventDefault();
  execute();
});
for (const sample of document.querySelectorAll("[data-example]")) {
  sample.addEventListener("click", () => {
    if (busy) return;
    form.elements.message.value = sample.dataset.example;
    execute();
  });
}
form.addEventListener("reset", () => setTimeout(execute, 0));
execute();
