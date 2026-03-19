import React, { useState, useEffect } from 'react';
import ProductCard from './components/ProductCard';

function App() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Check if we're on success or cancel page
  const urlParams = new URLSearchParams(window.location.search);
  const isSuccess = window.location.pathname === '/success';
  const isCancel = window.location.pathname === '/cancel';

  useEffect(() => {
    // Fetch products from API
    fetch('/api/products')
      .then(res => {
        if (!res.ok) {
          throw new Error('Failed to fetch products');
        }
        return res.json();
      })
      .then(data => {
        setProducts(data);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  // Success page
  if (isSuccess) {
    const sessionId = urlParams.get('session_id');
    const productId = urlParams.get('product_id');

    return (
      <div className="container">
        <div className="success-page">
          <h1>Thank You!</h1>
          <p>Your payment was successful.</p>
          <p>Your download should start automatically. If it doesn't, click below:</p>
          {productId && (
            <a href={`/api/download/${productId}`} className="back-button">
              Download Now
            </a>
          )}
          <br />
          <a href="/" className="back-button" style={{marginTop: '10px'}}>
            Back to Home
          </a>
        </div>
      </div>
    );
  }

  // Cancel page
  if (isCancel) {
    return (
      <div className="container">
        <div className="cancel-page">
          <h1>Payment Cancelled</h1>
          <p>Your payment was cancelled. No charges were made.</p>
          <a href="/" className="back-button">
            Back to Home
          </a>
        </div>
      </div>
    );
  }

  // Main page
  return (
    <div className="container">
      <header className="header">
        <h1>AutoLead Generator</h1>
        <p>Premium lead lists for professionals</p>
      </header>

      {loading && (
        <div className="loading">
          <p>Loading products...</p>
        </div>
      )}

      {error && (
        <div className="error">
          <p>Error: {error}</p>
          <p>Make sure the backend server is running on port 5000.</p>
        </div>
      )}

      {!loading && !error && products.length === 0 && (
        <div className="loading">
          <p>No products available yet. Check back later!</p>
        </div>
      )}

      {!loading && !error && products.length > 0 && (
        <div className="products-grid">
          {products.map(product => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}

      <footer className="footer">
        <p>&copy; {new Date().getFullYear()} AutoLead Generator. All rights reserved.</p>
        <p>Premium business leads for sales professionals</p>
      </footer>
    </div>
  );
}

export default App;
