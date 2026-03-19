import React, { useState } from 'react';

const BuyButton = ({ product, onSuccess, onError }) => {
  const [loading, setLoading] = useState(false);

  const handleClick = async () => {
    setLoading(true);
    try {
      // Create checkout session
      const response = await fetch('/api/create-checkout-session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          product_id: product.id
        })
      });
      
      const data = await response.json();
      
      if (data.error) {
        onError && onError(data.error);
        return;
      }
      
      // Redirect to Stripe checkout
      if (data.url) {
        window.location.href = data.url;
      } else if (data.id) {
        // Fallback: redirect to Stripe with session ID
        // This requires Stripe.js to be loaded
        const stripe = window.Stripe && window.Stripe('pk_test_your_key_here');
        if (stripe) {
          const { error } = await stripe.redirectToCheckout({ sessionId: data.id });
          if (error) {
            onError && onError(error.message);
          }
        } else {
          // If no Stripe, just redirect to download (for demo)
          window.location.href = `/api/download/${product.id}`;
        }
      }
    } catch (error) {
      console.error('Error:', error);
      onError && onError(error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <button 
      onClick={handleClick} 
      disabled={loading}
      className="buy-button"
    >
      {loading ? 'Processing...' : 'Buy Now'}
    </button>
  );
};

export default BuyButton;
