"use strict";
const capacity = document.querySelector('#capacity');
const capacityValue = document.querySelector('#capacity-value');
const fifoMeter = document.querySelector('#fifo-meter');
const rankedMeter = document.querySelector('#ranked-meter');
const fifoResult = document.getElementById('fifo-result');
const rankedResult = document.getElementById('ranked-result');
const comparisonResult = document.getElementById('comparison-result');
const missedCase = document.getElementById('missed-case');
const recoveredCase = document.getElementById('recovered-case');
function describe(item) {
    const identifier = item.identifierMatch ? 'a matching identifier' : 'no matching identifier';
    const record = item.supportingRecord ? 'a supporting record' : 'no supporting record';
    const sources = item.sources === 1 ? '1 independent source' : `${item.sources} independent sources`;
    return `${item.id} · ${item.allegation}. Arrival rank ${item.fifoRank}, evidence rank ${item.scoreRank}. Intake had ${identifier}, ${record}, and ${sources} across ${item.reportCount} report(s). Simulated follow-up corroborated the concern.`;
}
function render(study) {
    const count = Number(capacity.value);
    const result = study.comparison.find(row => row.capacity === count);
    if (!result)
        return;
    capacityValue.value = String(count);
    fifoMeter.max = count;
    rankedMeter.max = count;
    fifoMeter.value = result.fifo;
    rankedMeter.value = result.ranked;
    fifoResult.textContent = `${result.fifo} of ${count} reviews`;
    rankedResult.textContent = `${result.ranked} of ${count} reviews`;
    const gap = result.ranked - result.fifo;
    const relative = gap === 0 ? 'Both queues surfaced the same number of leads.'
        : `Evidence ranking surfaced ${Math.abs(gap)} ${gap > 0 ? 'more' : 'fewer'} review-worthy leads in the first ${count} reviews.`;
    comparisonResult.textContent = `${relative} It reached ${result.ranked} of the ${study.reviewWorthy} review-worthy leads in the synthetic week.`;
    const missed = study.audit.find(row => row.fifoRank <= count && row.scoreRank > count);
    const recovered = study.audit
        .filter(row => row.scoreRank <= count && row.fifoRank > count)
        .sort((a, b) => a.scoreRank - b.scoreRank)[0];
    missedCase.textContent = missed ? `Arrival order only · ${describe(missed)}`
        : 'No review-worthy lead was reached only by arrival order at this capacity.';
    recoveredCase.textContent = recovered ? `Evidence ranking only · ${describe(recovered)}`
        : 'No review-worthy lead was reached only by evidence ranking at this capacity.';
}
async function loadStudy() {
    try {
        const response = await fetch('../results.json');
        if (!response.ok)
            throw new Error('Study data is unavailable');
        const study = await response.json();
        render(study);
        capacity.addEventListener('input', () => render(study));
        document.getElementById('capacity-control').hidden = false;
    }
    catch {
        document.getElementById('interactive-error').hidden = false;
    }
}
void loadStudy();
