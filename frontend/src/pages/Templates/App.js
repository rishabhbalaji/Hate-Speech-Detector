import React from 'react';
import styled, { createGlobalStyle } from 'styled-components';
import HeroSection from './components/HeroSection';
import RSSCards from './components/RSSCards';
import logo from './logo.svg';

const GlobalStyle = createGlobalStyle`
  :root {
    --page-bg: #E8E8E8;
    --page-text: #030303;
    --box-bg: #030303;
    --box-text: #E8E8E8;
    --accent-orange: #FC8337;
    --accent-cyan: #1FBFCF;
    --accent-lime: #c2e812;
    --border-subtle: rgba(232, 232, 232, 0.2);
    --shadow-color: rgba(0, 0, 0, 0.4);
    --input-border-focus: var(--accent-cyan);
    --button-text-on-accent: #030303;
  }
  
  body {
    font-family: 'Montserrat', Arial, sans-serif;
    background: var(--page-bg);
    margin: 0;
    padding: 0;
    color: var(--page-text);
  }
`;

const Navbar = styled.nav`
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24px 48px 0 48px;
  background: var(--page-bg);
  @media (max-width: 900px) {
    flex-direction: column;
    gap: 16px;
    padding: 24px 16px 0 16px;
  }
`;
const LogoWrap = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
`;
const LogoImg = styled.img`
  height: 48px;
`;

const NavLinks = styled.div`
  display: flex;
  gap: 32px;
  font-size: 1.2rem;
  font-weight: 500;
  margin-right: 980px;
  button {
    background: none;
    border: none;
    color: var(--page-text);
    text-decoration: none;
    font-size: 1.2rem;
    font-weight: 500;
    cursor: pointer;
    &:hover {
      text-decoration: underline;
    }
    &.active {
      font-weight: 700;
    }
  }
`;
const LoginBtn = styled.button`
  background: var(--accent-lime);
  color: var(--button-text-on-accent);
  border: none;
  border-radius: 24px;
  padding: 10px 28px;
  font-size: 1.1rem;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 0 2px 8px var(--shadow-color);
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 8px;
  &:hover {
    background: #a8d010;
    transform: translateY(-2px);
    box-shadow: 0 8px 20px var(--shadow-color);
  }
`;

function App() {
  return (
    <>
      <GlobalStyle />
      <Navbar>
        <LogoWrap>
          <LogoImg src={logo} alt="Logo" />
        </LogoWrap>
        <NavLinks>
          <button className="active">Home</button>
          <button>Blog</button>
          <button>About</button>
          <button>Help</button>
        </NavLinks>
        <LoginBtn>
          Login <span>→</span>
        </LoginBtn>
      </Navbar>
      <HeroSection />
      <RSSCards />
    </>
  );
}

export default App;
