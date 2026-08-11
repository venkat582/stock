import { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import Head from 'next/head'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function Home() {
  const [stocks, setStocks] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const router = useRouter()

  useEffect(() => {
    fetchStocks()
  }, [])

  const fetchStocks = async () => {
    try {
      setLoading(true)
      const response = await axios.get(`${API_URL}/stocks`)
      setStocks(response.data.stocks || [])
      setError(null)
    } catch (err) {
      console.error('Error fetching stocks:', err)
      setError('Failed to fetch stocks. Please make sure the backend is running.')
    } finally {
      setLoading(false)
    }
  }

  const handleStockClick = (stockName) => {
    router.push(`/stock/${stockName.toLowerCase()}`)
  }

  return (
    <>
      <Head>
        <title>Stock Price Prediction</title>
        <meta name="description" content="Predict stock prices using AI" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
        <header className="bg-white shadow-lg">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <h1 className="text-4xl md:text-5xl font-bold text-center text-gray-800">
              STOCK PRICE PREDICTION
            </h1>
            <p className="text-center text-gray-600 mt-2">
              AI-Powered Stock Price Forecasting for Nifty 50
            </p>
          </div>
        </header>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          {loading ? (
            <div className="flex justify-center items-center min-h-[400px]">
              <div className="text-center">
                <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
                <p className="mt-4 text-gray-600">Loading stocks...</p>
              </div>
            </div>
          ) : error ? (
            <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
              <p className="text-red-800">{error}</p>
              <button
                onClick={fetchStocks}
                className="mt-4 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
              >
                Retry
              </button>
            </div>
          ) : stocks.length === 0 ? (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 text-center">
              <p className="text-yellow-800">No stocks available. Please train models first.</p>
            </div>
          ) : (
            <>
              <div className="mb-8 text-center">
                <p className="text-gray-600 text-lg">
                  Select a stock to view predictions and analytics
                </p>
                <p className="text-gray-500 text-sm mt-2">
                  {stocks.length} stocks available
                </p>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
                {stocks.map((stock) => (
                  <button
                    key={stock}
                    onClick={() => handleStockClick(stock)}
                    className="group relative bg-white rounded-xl shadow-md hover:shadow-xl transition-all duration-300 p-6 text-center transform hover:-translate-y-1 border-2 border-transparent hover:border-blue-500"
                  >
                    <div className="flex flex-col items-center">
                      <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-blue-600 rounded-lg flex items-center justify-center mb-3 group-hover:scale-110 transition-transform">
                        <span className="text-white font-bold text-lg">
                          {stock.charAt(0)}
                        </span>
                      </div>
                      <h3 className="font-semibold text-gray-800 text-sm md:text-base group-hover:text-blue-600 transition-colors">
                        {stock}
                      </h3>
                    </div>
                  </button>
                ))}
              </div>
            </>
          )}
        </main>

        <footer className="bg-white border-t border-gray-200 mt-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <p className="text-center text-gray-500 text-sm">
              © 2024 Stock Price Prediction System | Powered by LSTM Neural Networks
            </p>
          </div>
        </footer>
      </div>
    </>
  )
}

