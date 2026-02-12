async function getJSON(url) {
  const r = await fetch(url);
  return await r.json();
}

async function makeChart(canvasId, type, url, labelText) {
  const ctx = document.getElementById(canvasId);
  const payload = await getJSON(url);

  new Chart(ctx, {
    type: type,
    data: {
      labels: payload.labels,
      datasets: [{ label: labelText, data: payload.data }]
    },
    options: { responsive: true }
  });
}

(async () => {
  await makeChart("salesTrend", "line", "/charts/sales-trend/", "Revenue per day");
  await makeChart("topProducts", "bar", "/charts/top-products/", "Top products (qty)");
  await makeChart("ordersStatus", "pie", "/charts/orders-status/", "Orders by status");
  await makeChart("revCategory", "doughnut", "/charts/revenue-category/", "Revenue by category");
})();
