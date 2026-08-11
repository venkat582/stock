import { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import Head from 'next/head'
import Link from 'next/link'
import axios from 'axios'
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function StockDetails() {
  const router = useRouter()
  const { name } = router.query
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [showFundamentals, setShowFundamentals] = useState(false)
  const [showNews, setShowNews] = useState(false)
  const [showLast30Days, setShowLast30Days] = useState(false)

  useEffect(() => {
    if (name) {
      fetchStockData(name)
    }
  }, [name])

  const fetchStockData = async (stockName) => {
    try {
      setLoading(true)
      setError(null)
      const response = await axios.get(`${API_URL}/predict/${stockName}`, {
        timeout: 60000
      })
      setData(response.data)
    } catch (err) {
      console.error('Error:', err)
      setError(err.response?.data?.detail || 'Failed to load stock data')
    } finally {
      setLoading(false)
    }
  }

  // Prepare chart data
  const chartData = data?.chart_data ? data.chart_data.dates.map((date, index) => ({
    date: new Date(date).toLocaleDateString('en-IN', { month: 'short', day: 'numeric' }),
    fullDate: date,
    actual: data.chart_data.actual[index],
    predicted: data.chart_data.predicted[index]
  })) : []

  // Custom tooltip for chart
  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 border border-gray-200 rounded-lg shadow-lg">
          <p className="font-semibold text-gray-800 mb-2">
            {payload[0]?.payload?.fullDate ? new Date(payload[0].payload.fullDate).toLocaleDateString('en-IN') : ''}
          </p>
          {payload.map((entry, index) => (
            <p key={index} style={{ color: entry.color }} className="text-sm">
              {entry.name}: ₹{Number(entry.value).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
            </p>
          ))}
        </div>
      )
    }
    return null
  }

  if (loading) {
    return (
      <>
        <Head>
          <title>Loading... | Stock Price Prediction</title>
        </Head>
        <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center">
          <div className="text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
            <p className="mt-4 text-gray-600">Loading predictions...</p>
          </div>
        </div>
      </>
    )
  }

  if (error) {
    return (
      <>
        <Head>
          <title>Error | Stock Price Prediction</title>
        </Head>
        <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center px-4">
          <div className="bg-white rounded-xl shadow-lg p-8 max-w-md w-full text-center">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">Error</h2>
            <p className="text-gray-600 mb-6">{error}</p>
            <Link
              href="/"
              className="inline-block px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              Back to Home
            </Link>
          </div>
        </div>
      </>
    )
  }

  if (!data) {
    return null
  }

  return (
    <>
      <Head>
        <title>{data.stock_name} | Stock Price Prediction</title>
      </Head>

      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
        <header className="bg-white shadow-lg">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <Link
              href="/"
              className="text-blue-600 hover:text-blue-700 font-medium flex items-center mb-4"
            >
              ← Back to Home
            </Link>
            <h1 className="text-3xl md:text-4xl font-bold text-gray-800">
              {data.stock_name}
            </h1>
          </div>
        </header>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Metrics Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl shadow-lg p-6 text-white">
              <h3 className="text-sm font-medium opacity-90 mb-2">Next Day Prediction</h3>
              <p className="text-3xl font-bold">₹{Number(data.next_day_prediction).toLocaleString('en-IN', { maximumFractionDigits: 2 })}</p>
            </div>

            <div className="bg-gradient-to-br from-green-500 to-green-600 rounded-xl shadow-lg p-6 text-white">
              <h3 className="text-sm font-medium opacity-90 mb-2">Accuracy</h3>
              <p className="text-3xl font-bold">{data.accuracy}%</p>
            </div>

            <div className="bg-gradient-to-br from-purple-500 to-purple-600 rounded-xl shadow-lg p-6 text-white">
              <h3 className="text-sm font-medium opacity-90 mb-2">Precision</h3>
              <p className="text-3xl font-bold">{data.precision}%</p>
            </div>

            <div className="bg-gradient-to-br from-orange-500 to-orange-600 rounded-xl shadow-lg p-6 text-white">
              <h3 className="text-sm font-medium opacity-90 mb-2">RMSE</h3>
              <p className="text-3xl font-bold">
  {data.rmse ? `${Number(data.rmse).toFixed(2)}%` : 'N/A'}
</p>
            </div>
          </div>

          {/* Interactive Chart */}
          <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">
              Actual vs Predicted Prices
            </h2>
            {chartData.length > 0 ? (
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                  <XAxis 
                    dataKey="date" 
                    stroke="#6b7280"
                    angle={-45}
                    textAnchor="end"
                    height={80}
                  />
                  <YAxis 
                    stroke="#6b7280"
                    tickFormatter={(value) => `₹${(value / 1000).toFixed(0)}K`}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="actual" 
                    stroke="#2563eb" 
                    strokeWidth={2}
                    dot={false}
                    name="Actual"
                  />
                  <Line 
                    type="monotone" 
                    dataKey="predicted" 
                    stroke="#dc2626" 
                    strokeWidth={2}
                    dot={false}
                    name="Predicted"
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="w-full h-96 flex items-center justify-center text-gray-500">
                No chart data available
              </div>
            )}
          </div>

          {/* Action Buttons */}
          <div className="mb-8 flex flex-wrap justify-center gap-4">
            {data.fundamentals && (
              <button
                onClick={() => setShowFundamentals(!showFundamentals)}
                className="px-6 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-lg shadow-lg hover:shadow-xl transition-all duration-300 font-semibold flex items-center gap-2"
              >
                {showFundamentals ? (
                  <>
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" />
                    </svg>
                    Hide Fundamentals
                  </>
                ) : (
                  <>
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    View Fundamentals
                  </>
                )}
              </button>
            )}
            
            {data.news_sentiment && data.news_sentiment.top_news && data.news_sentiment.top_news.length > 0 && (
              <button
                onClick={() => setShowNews(!showNews)}
                className="px-6 py-3 bg-gradient-to-r from-green-600 to-emerald-600 text-white rounded-lg shadow-lg hover:shadow-xl transition-all duration-300 font-semibold flex items-center gap-2"
              >
                {showNews ? (
                  <>
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                    Hide News
                  </>
                ) : (
                  <>
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 20H5a2 2 0 01-2-2V6a2 2 0 012-2h10a2 2 0 012 2v1m2 13a2 2 0 01-2-2V7m2 13a2 2 0 002-2V9a2 2 0 00-2-2h-2m-4-3H9M7 16h6M7 8h6v4H7V8z" />
                    </svg>
                    View News & Sentiment
                  </>
                )}
              </button>
            )}
            
            <button
              onClick={() => setShowLast30Days(!showLast30Days)}
              className="px-6 py-3 bg-gradient-to-r from-orange-600 to-red-600 text-white rounded-lg shadow-lg hover:shadow-xl transition-all duration-300 font-semibold flex items-center gap-2"
            >
              {showLast30Days ? (
                <>
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" />
                  </svg>
                  Hide Last 30 Days
                </>
              ) : (
                <>
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                  View Last 30 Days
                </>
              )}
            </button>
          </div>

          {/* Fundamentals Section */}
          {showFundamentals && data.fundamentals && (
            <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
              <h2 className="text-2xl font-bold text-gray-800 mb-6">
                Stock Fundamentals
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                <div className="bg-blue-50 rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-600 mb-1">Market Capitalization</h3>
                  <p className="text-2xl font-bold text-blue-700">{data.fundamentals.market_cap || 'N/A'}</p>
                </div>
                <div className="bg-green-50 rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-600 mb-1">Current Price</h3>
                  <p className="text-2xl font-bold text-green-700">
                    {data.fundamentals.current_price ? `₹${Number(data.fundamentals.current_price).toLocaleString('en-IN', { maximumFractionDigits: 2 })}` : 'N/A'}
                  </p>
                </div>
                <div className="bg-purple-50 rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-600 mb-1">P/E Ratio</h3>
                  <p className="text-2xl font-bold text-purple-700">
                    {data.fundamentals.pe_ratio ? Number(data.fundamentals.pe_ratio).toFixed(2) : 'N/A'}
                  </p>
                </div>
                <div className="bg-orange-50 rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-600 mb-1">P/B Ratio</h3>
                  <p className="text-2xl font-bold text-orange-700">
                    {data.fundamentals.pb_ratio ? Number(data.fundamentals.pb_ratio).toFixed(2) : 'N/A'}
                  </p>
                </div>
                <div className="bg-yellow-50 rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-600 mb-1">Dividend Yield</h3>
                  <p className="text-2xl font-bold text-yellow-700">
                    {data.fundamentals.dividend_yield ? `${(data.fundamentals.dividend_yield).toFixed(2)}%` : 'N/A'}
                  </p>
                </div>
                <div className="bg-red-50 rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-600 mb-1">52 Week High</h3>
                  <p className="text-2xl font-bold text-red-700">
                    {data.fundamentals['52_week_high'] ? `₹${Number(data.fundamentals['52_week_high']).toLocaleString('en-IN', { maximumFractionDigits: 2 })}` : 'N/A'}
                  </p>
                </div>
                <div className="bg-indigo-50 rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-600 mb-1">52 Week Low</h3>
                  <p className="text-2xl font-bold text-indigo-700">
                    {data.fundamentals['52_week_low'] ? `₹${Number(data.fundamentals['52_week_low']).toLocaleString('en-IN', { maximumFractionDigits: 2 })}` : 'N/A'}
                  </p>
                </div>
                <div className="bg-teal-50 rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-600 mb-1">Sector</h3>
                  <p className="text-xl font-bold text-teal-700">{data.fundamentals.sector || 'N/A'}</p>
                </div>
                <div className="bg-pink-50 rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-600 mb-1">Industry</h3>
                  <p className="text-lg font-bold text-pink-700">{data.fundamentals.industry || 'N/A'}</p>
                </div>
              </div>

              {/* Financial Results */}
              {data.fundamentals.financials && data.fundamentals.financials.year && (
                <div className="mt-6 pt-6 border-t border-gray-200">
                  <h3 className="text-xl font-bold text-gray-800 mb-4">
                    Last Year Financial Results ({data.fundamentals.financials.year})
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    {data.fundamentals.financials.total_revenue && (
                      <div className="bg-gray-50 rounded-lg p-4">
                        <h4 className="text-sm font-medium text-gray-600 mb-1">Total Revenue</h4>
                        <p className="text-xl font-bold text-gray-800">
                          ₹{Number(data.fundamentals.financials.total_revenue / 1e9).toFixed(2)}B
                        </p>
                      </div>
                    )}
                    {data.fundamentals.financials.net_income && (
                      <div className="bg-gray-50 rounded-lg p-4">
                        <h4 className="text-sm font-medium text-gray-600 mb-1">Net Income</h4>
                        <p className="text-xl font-bold text-gray-800">
                          ₹{Number(data.fundamentals.financials.net_income / 1e9).toFixed(2)}B
                        </p>
                      </div>
                    )}
                    {data.fundamentals.financials.total_assets && (
                      <div className="bg-gray-50 rounded-lg p-4">
                        <h4 className="text-sm font-medium text-gray-600 mb-1">Total Assets</h4>
                        <p className="text-xl font-bold text-gray-800">
                          ₹{Number(data.fundamentals.financials.total_assets / 1e9).toFixed(2)}B
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* News & Sentiment Section */}
          {showNews && data.news_sentiment && data.news_sentiment.top_news && (
            <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-2xl font-bold text-gray-800">
                  News & Sentiment Analysis
                </h2>
                <div className="flex items-center gap-4">
                  <div className={`px-4 py-2 rounded-lg font-semibold ${
                    data.news_sentiment.sentiment_label === 'Positive' ? 'bg-green-100 text-green-800' :
                    data.news_sentiment.sentiment_label === 'Negative' ? 'bg-red-100 text-red-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {data.news_sentiment.sentiment_label} ({data.news_sentiment.sentiment_score})
                  </div>
                  <span className="text-sm text-gray-600">
                    {data.news_sentiment.total_news} articles analyzed
                  </span>
                </div>
              </div>
              
              <div className="space-y-4">
                {data.news_sentiment.top_news.map((article, index) => (
                  <div 
                    key={index}
                    className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex-1">
                        <h3 className="font-semibold text-gray-800 mb-1">{article.title}</h3>
                        <div className="flex items-center gap-4 text-sm text-gray-600">
                          <span>{article.publisher}</span>
                          <span>•</span>
                          <span>{article.date}</span>
                        </div>
                      </div>
                      <div className={`ml-4 px-3 py-1 rounded-full text-xs font-semibold ${
                        article.sentiment_label === 'Positive' ? 'bg-green-100 text-green-800' :
                        article.sentiment_label === 'Negative' ? 'bg-red-100 text-red-800' :
                        'bg-gray-100 text-gray-800'
                      }`}>
                        {article.sentiment_label} ({article.sentiment_score})
                      </div>
                    </div>
                    {article.link && (
                      <a
                        href={article.link}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-blue-600 hover:text-blue-700 text-sm font-medium inline-flex items-center gap-1 mt-2"
                      >
                        Read more
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                        </svg>
                      </a>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Last 30 Days Table */}
          {showLast30Days && (
            <div className="bg-white rounded-xl shadow-lg p-6">
              <h2 className="text-2xl font-bold text-gray-800 mb-4">
                Last 30 Days Performance
              </h2>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actual Price</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Predicted Price</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Difference</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {data.last_30_days && data.last_30_days.dates && data.last_30_days.dates.map((date, index) => {
                      const actual = data.last_30_days.actual[index]
                      const predicted = data.last_30_days.predicted[index]
                      const difference = actual - predicted
                      const diffPercent = actual ? ((difference / actual) * 100).toFixed(2) : '0.00'
                      
                      return (
                        <tr key={index} className="hover:bg-gray-50">
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {new Date(date).toLocaleDateString('en-IN')}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                            ₹{Number(actual).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700">
                            ₹{Number(predicted).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                          </td>
                          <td className={`px-6 py-4 whitespace-nowrap text-sm font-medium ${
                            difference >= 0 ? 'text-green-600' : 'text-red-600'
                          }`}>
                            {difference >= 0 ? '+' : ''}₹{Number(difference).toFixed(2)} ({diffPercent}%)
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </main>

        <footer className="bg-white border-t border-gray-200 mt-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <p className="text-center text-gray-500 text-sm">
              © 2024 Stock Price Prediction System
            </p>
          </div>
        </footer>
      </div>
    </>
  )
}
