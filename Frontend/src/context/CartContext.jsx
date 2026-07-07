import { createContext, useContext, useEffect, useState } from "react";
import { cartApi } from "../services";
import { useAuth } from "./AuthContext";

const CartContext = createContext(null);

const EMPTY = { items: [], subtotal: 0, tax: 0, shipping: 0, total: 0 };

export function CartProvider({ children }) {
  const { isAuthenticated } = useAuth();
  const [cart, setCart] = useState(EMPTY);
  const [loading, setLoading] = useState(false);

  const refresh = async () => {
    if (!isAuthenticated) {
      setCart(EMPTY);
      return;
    }
    setLoading(true);
    try {
      const data = await cartApi.get();
      setCart(data);
    } finally {
      setLoading(false);
    }
  };

  // Sync cart whenever auth state changes.
  useEffect(() => {
    refresh();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isAuthenticated]);

  const addItem = async (productId, quantity = 1) => {
    const data = await cartApi.add(productId, quantity);
    setCart(data);
  };

  const updateItem = async (itemId, quantity) => {
    const data = await cartApi.update(itemId, quantity);
    setCart(data);
  };

  const removeItem = async (itemId) => {
    const data = await cartApi.remove(itemId);
    setCart(data);
  };

  const clear = async () => {
    await cartApi.clear();
    setCart(EMPTY);
  };

  const count = cart.items.reduce((sum, i) => sum + i.quantity, 0);

  const value = { cart, count, loading, refresh, addItem, updateItem, removeItem, clear };
  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

export function useCart() {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error("useCart must be used within CartProvider");
  return ctx;
}
