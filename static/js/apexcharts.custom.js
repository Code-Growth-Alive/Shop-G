function generateData(e, t, o) { 
    var r = [];
    for (var a = 0; a < t; a++) { 
        var s = Math.floor(750 * Math.random()) + 1;
        var i = Math.floor(Math.random() * (o.max - o.min + 1)) + o.min;
        var l = Math.floor(61 * Math.random()) + 15;
        r.push([s, i, l]);
    } 
    return r;
}

// Column Chart
var columnChartOptions = {
    series: [{
        name: "Orders",
        data: [32, 6, 44, 55, 30, 24, 67, 22, 43, 32, 66, 44, 55, 41, 24, 67, 22, 43]
    }, {
        name: "Visitors",
        data: [7, 30, 13, 23, 20, 12, 8, 13, 27, 7, 30, 13, 23, 20, 12, 8, 13, 27]
    }],
    chart: {
        type: "bar",
        height: 350,
        stacked: false,
        columnWidth: "70%",
        zoom: { enabled: true },
        toolbar: { show: false },
        background: "transparent"
    },
    dataLabels: { enabled: false },
    theme: { mode: colors.chartTheme },
    responsive: [{
        breakpoint: 480,
        options: { legend: { position: "bottom", offsetX: -10, offsetY: 0 } }
    }],
    plotOptions: {
        bar: {
            horizontal: false,
            columnWidth: "40%",
            borderRadius: 30,
            enableShades: false,
            endingShape: "rounded"
        }
    },
    xaxis: {
        type: "datetime",
        categories: ["01/01/2020 GMT", "01/02/2020 GMT", "01/03/2020 GMT", "01/04/2020 GMT", "01/05/2020 GMT", 
                    "01/06/2020 GMT", "01/07/2020 GMT", "01/08/2020 GMT", "01/09/2020 GMT", "01/10/2020 GMT", 
                    "01/11/2020 GMT", "01/12/2020 GMT", "01/13/2020 GMT", "01/14/2020 GMT", "01/15/2020 GMT", 
                    "01/16/2020 GMT", "01/17/2020 GMT", "01/18/2020 GMT"],
        labels: { show: true, style: { colors: colors.mutedColor, cssClass: "text-muted", fontFamily: base.defaultFontFamily } },
        axisBorder: { show: false }
    },
    yaxis: {
        labels: { show: true, style: { colors: colors.mutedColor, cssClass: "text-muted", fontFamily: base.defaultFontFamily } }
    },
    legend: {
        position: "top",
        fontFamily: base.defaultFontFamily,
        fontWeight: 400,
        labels: { colors: colors.mutedColor, useSeriesColors: false },
        markers: {
            width: 10, height: 10, strokeWidth: 0, strokeColor: "#fff",
            fillColors: [extend.primaryColor, extend.primaryColorLighter],
            radius: 6
        },
        itemMargin: { horizontal: 10, vertical: 0 }
    },
    fill: { opacity: 1, colors: [base.primaryColor, extend.primaryColorLighter] },
    grid: {
        show: true,
        borderColor: colors.borderColor,
        xaxis: { lines: { show: false } },
        yaxis: { lines: { show: true } }
    }
};
var columnChartCtn = document.querySelector("#columnChart");
if (columnChartCtn) {
    var columnChart = new ApexCharts(columnChartCtn, columnChartOptions);
    columnChart.render();
}

// Line Chart Widget
var lineChartWidgetOptions = {
    series: [{
        name: "Page views",
        data: [31, 28, 30, 51, 42, 88, 86, 31, 40, 28, 31, 58, 30, 51, 42, 109, 100, 116]
    }, {
        name: "Visitors",
        data: [11, 45, 20, 32, 34, 52, 41, 11, 32, 45, 11, 75, 20, 32, 34, 52, 41, 81]
    }],
    chart: {
        height: 140,
        type: "line",
        toolbar: { show: false },
        zoom: { enabled: false }
    },
    theme: { mode: colors.chartTheme },
    stroke: {
        show: true,
        curve: "straight",
        lineCap: "butt",
        colors: chartColors,
        width: [3, 2]
    },
    dataLabels: { enabled: false },
    markers: { size: 0 },
    xaxis: {
        type: "datetime",
        categories: ["01/01/2020 GMT", "01/02/2020 GMT", "01/03/2020 GMT", "01/04/2020 GMT", "01/05/2020 GMT", 
                    "01/06/2020 GMT", "01/07/2020 GMT", "01/08/2020 GMT", "01/09/2020 GMT", "01/10/2020 GMT", 
                    "01/11/2020 GMT", "01/12/2020 GMT", "01/13/2020 GMT", "01/14/2020 GMT", "01/15/2020 GMT", 
                    "01/16/2020 GMT", "01/17/2020 GMT", "01/18/2020 GMT"],
        labels: { show: false },
        axisBorder: { show: false },
        axisTicks: { show: false }
    },
    yaxis: { labels: { show: false } },
    legend: { show: false },
    grid: { show: false, padding: { top: 0, right: 0, bottom: 0, left: -5 } }
};
var lineChartWidgetCtn = document.querySelector("#lineChartWidget");
if (lineChartWidgetCtn) {
    var lineChartWidget = new ApexCharts(lineChartWidgetCtn, lineChartWidgetOptions);
    lineChartWidget.render();
}

// Donut Chart Widget
var donutChartWidgetOptions = {
    series: [44, 55, 20, 40, 17],
    chart: {
        type: "donut",
        height: 180,
        zoom: { enabled: false },
        toolbar: { show: false }
    },
    theme: { mode: colors.chartTheme },
    plotOptions: {
        pie: {
            donut: { size: "40%", background: "transparent" },
            expandOnClick: false
        }
    },
    labels: ["Clothing", "Shoes", "Others", "Electronics", "Books"],
    dataLabels: {
        enabled: true,
        style: { fontSize: "10px", fontFamily: base.defaultFontFamily, fontWeight: "300" }
    },
    legend: { show: false },
    stroke: { show: false, colors: colors.borderColor, width: 1 },
    fill: { opacity: 1, colors: chartColors }
};
var donutChartWidgetCtn = document.querySelector("#donutChartWidget");
if (donutChartWidgetCtn) {
    var donutChartWidget = new ApexCharts(donutChartWidgetCtn, donutChartWidgetOptions);
    donutChartWidget.render();
}

// Radial Bar Chart
var radialbarOptions = {
    series: [90],
    chart: {
        height: 200,
        type: "radialBar"
    },
    plotOptions: {
        radialBar: {
            hollow: { size: "75%" },
            track: { background: colors.borderColor },
            dataLabels: {
                name: { fontSize: "0.875rem", offsetY: -10, show: true, color: colors.mutedColor },
                value: { fontSize: "1.53125rem", offsetY: 5, show: true, color: colors.headingColor },
                total: { show: true, label: "Percent", color: colors.mutedColor }
            }
        }
    },
    fill: {
        type: "gradient",
        gradient: {
            shade: "light",
            gradientFromColors: [extend.primaryColorLighter],
            gradientToColors: [extend.primaryColorDark],
            stops: [20, 100]
        }
    },
    stroke: { lineCap: "round" },
    labels: ["CPU"]
};
var radialbar = document.querySelector("#radialbar");
if (radialbar) {
    var radialbarChart = new ApexCharts(radialbar, radialbarOptions);
    radialbarChart.render();
}
