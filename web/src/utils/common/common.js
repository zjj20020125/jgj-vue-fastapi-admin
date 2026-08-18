import dayjs from 'dayjs'

/**
 * @desc  格式化时间
 * @param {(Object|string|number)} time
 * @param {string} format
 * @returns {string | null}
 */
export function formatDateTime(time = undefined, format = 'YYYY-MM-DD HH:mm:ss') {
  return dayjs(time).format(format)
}

export function formatDate(date = undefined, format = 'YYYY-MM-DD') {
  return formatDateTime(date, format)
}

/**
 * @desc  函数节流
 * @param {Function} fn
 * @param {Number} wait
 * @returns {Function}
 */
export function throttle(fn, wait) {
  var context, args
  var previous = 0

  return function () {
    var now = +new Date()
    context = this
    args = arguments
    if (now - previous > wait) {
      fn.apply(context, args)
      previous = now
    }
  }
}

/**
 * @desc  函数防抖
 * @param {Function} func
 * @param {number} wait
 * @param {boolean} immediate
 * @return {*}
 */
export function debounce(method, wait, immediate) {
  let timeout
  return function (...args) {
    let context = this
    if (timeout) {
      clearTimeout(timeout)
    }
    // 立即执行需要两个条件，一是immediate为true，二是timeout未被赋值或被置为null
    if (immediate) {
      /**
       * 如果定时器不存在，则立即执行，并设置一个定时器，wait毫秒后将定时器置为null
       * 这样确保立即执行后wait毫秒内不会被再次触发
       */
      let callNow = !timeout
      timeout = setTimeout(() => {
        timeout = null
      }, wait)
      if (callNow) {
        method.apply(context, args)
      }
    } else {
      // 如果immediate为false，则函数wait毫秒后执行
      timeout = setTimeout(() => {
        /**
         * args是一个类数组对象，所以使用fn.apply
         * 也可写作method.call(context, ...args)
         */
        method.apply(context, args)
      }, wait)
    }
  }
}

export function convertSscxStatisticsData(data, options = {}) {
  const {
    sortBy = 'value',
    sortOrder = 'desc',
    limit = 15,
    excludeZero = true,
    minValue = 1
  } = options;

  if (!data || typeof data !== 'object') {
    return [];
  }

  let result = Object.entries(data)
    .map(([key, value]) => ({
      name: key,
      value: typeof value === 'number' ? value : 0,
      rawValue: value
    }));

  if (excludeZero) {
    result = result.filter(item => item.value >= minValue);
  }

  result.sort((a, b) => {
    const compare = sortBy === 'name' 
      ? a.name.localeCompare(b.name)
      : a.value - b.value;
    return sortOrder === 'desc' ? -compare : compare;
  });

  if (limit > 0) {
    result = result.slice(0, limit);
  }

  return result;
}

export function convertSscxTrendData(data, options = {}) {
  const {
    sortBy = 'date',
    sortOrder = 'asc'
  } = options;

  if (!data || typeof data !== 'object') {
    return [];
  }

  let result = Object.entries(data)
    .map(([date, value]) => ({
      date,
      value: typeof value === 'number' ? value : 0,
      rawValue: value
    }));

  result.sort((a, b) => {
    const compare = sortBy === 'date'
      ? new Date(a.date) - new Date(b.date)
      : a.value - b.value;
    return sortOrder === 'desc' ? -compare : compare;
  });

  return result;
}

export function getSscxDataSummary(data, isTrend = false) {
  if (!data || typeof data !== 'object') {
    return {
      total: 0,
      count: 0,
      average: 0,
      max: 0,
      min: 0,
      maxItem: null,
      minItem: null
    };
  }

  const values = Object.values(data).filter(v => typeof v === 'number');
  
  if (values.length === 0) {
    return {
      total: 0,
      count: 0,
      average: 0,
      max: 0,
      min: 0,
      maxItem: null,
      minItem: null
    };
  }

  const total = values.reduce((sum, v) => sum + v, 0);
  const count = values.length;
  const max = Math.max(...values);
  const min = Math.min(...values);

  let maxItem = null;
  let minItem = null;

  for (const [key, value] of Object.entries(data)) {
    if (typeof value === 'number') {
      if (value === max) maxItem = key;
      if (value === min) minItem = key;
    }
  }

  return {
    total: Math.round(total * 100) / 100,
    count,
    average: Math.round((total / count) * 100) / 100,
    max,
    min,
    maxItem,
    minItem,
    dataType: isTrend ? 'trend' : 'statistics'
  };
}

export function getSscxChartConfig(type = 'line', options = {}) {
  const {
    title = '',
    xAxisLabel = '日期',
    yAxisLabel = '数值',
    color = '#409EFF',
    smooth = true,
    showLegend = true,
    animation = true
  } = options;

  const baseConfig = {
    tooltip: {
      trigger: type === 'pie' ? 'item' : 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e0e0e0',
      borderWidth: 1,
      textStyle: {
        color: '#333'
      }
    },
    legend: {
      show: showLegend,
      bottom: 0
    },
    animation: animation,
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '10%',
      containLabel: true
    }
  };

  if (type === 'line' || type === 'bar') {
    baseConfig.xAxis = {
      type: 'category',
      data: [],
      name: xAxisLabel,
      axisLabel: {
        rotate: 45,
        fontSize: 12
      }
    };
    baseConfig.yAxis = {
      type: 'value',
      name: yAxisLabel
    };
    baseConfig.series = [{
      type,
      smooth: type === 'line' ? smooth : undefined,
      data: [],
      itemStyle: {
        color
      }
    }];
  } else if (type === 'pie') {
    baseConfig.series = [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '50%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 8,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: false
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 16,
          fontWeight: 'bold'
        }
      },
      labelLine: {
        show: false
      },
      data: []
    }];
  }

  return baseConfig;
}
