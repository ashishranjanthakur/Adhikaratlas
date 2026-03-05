#!/usr/bin/env python3
"""
🚀 FRA Atlas Quick Deployment Script
This script helps you deploy your FRA Atlas project quickly.
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(cmd, description=""):
    """Run a command and handle errors gracefully."""
    print(f"🔄 {description}")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} - Success")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Failed: {e.stderr}")
        return None

def check_git_status():
    """Check if git is initialized and has commits."""
    if not Path('.git').exists():
        print("⚠️  Git not initialized. Initializing...")
        run_command("git init", "Initialize git repository")
        return False
    
    # Check if there are commits
    result = run_command("git log --oneline -1", "Check git history")
    return result is not None

def deploy_to_railway():
    """Deploy to Railway platform."""
    print("\n🚂 Railway Deployment")
    print("="*50)
    
    # Check if Railway CLI is installed
    railway_check = run_command("railway --version", "Check Railway CLI")
    if not railway_check:
        print("❌ Railway CLI not found. Please install it:")
        print("   npm install -g @railway/cli")
        print("   Or visit: https://railway.app/cli")
        return False
    
    # Login to Railway
    print("🔐 Please login to Railway...")
    if not run_command("railway login", "Railway login"):
        return False
    
    # Deploy the project
    if not run_command("railway up", "Deploy to Railway"):
        return False
    
    print("\n🎉 Deployment initiated! Check Railway dashboard for status.")
    return True

def deploy_with_docker():
    """Deploy using Docker."""
    print("\n🐳 Docker Deployment")
    print("="*50)
    
    # Check if Docker is installed
    docker_check = run_command("docker --version", "Check Docker")
    if not docker_check:
        print("❌ Docker not found. Please install Docker Desktop:")
        print("   https://www.docker.com/products/docker-desktop/")
        return False
    
    # Build Docker image
    if not run_command("docker build -t fra-atlas .", "Build Docker image"):
        return False
    
    # Stop existing container if running
    run_command("docker stop fra-atlas-container 2>/dev/null || true", "Stop existing container")
    run_command("docker rm fra-atlas-container 2>/dev/null || true", "Remove existing container")
    
    # Run new container
    if not run_command("docker run -d --name fra-atlas-container -p 5001:5001 fra-atlas", "Run Docker container"):
        return False
    
    print("\n🎉 Docker deployment complete!")
    print("🌐 Your app is running at: http://localhost:5001")
    return True

def prepare_for_deployment():
    """Prepare project for deployment."""
    print("🔧 Preparing project for deployment...")
    
    # Create uploads directory if it doesn't exist
    os.makedirs('uploads', exist_ok=True)
    print("✅ Created uploads directory")
    
    # Check if requirements.txt exists
    if not Path('requirements.txt').exists():
        print("❌ requirements.txt not found!")
        return False
    
    # Git setup
    if not check_git_status():
        # Add all files and make initial commit
        run_command("git add .", "Add all files")
        run_command('git commit -m "Initial commit - FRA Atlas deployment ready"', "Initial commit")
    
    return True

def main():
    """Main deployment function."""
    print("🚀 FRA Atlas Deployment Script")
    print("="*50)
    
    # Check if we're in the right directory
    if not Path('server.py').exists():
        print("❌ server.py not found. Please run this script from the FRA_Prototype directory.")
        sys.exit(1)
    
    # Prepare project
    if not prepare_for_deployment():
        print("❌ Failed to prepare project for deployment.")
        sys.exit(1)
    
    print("\n📋 Choose your deployment method:")
    print("1. 🚂 Railway (Free, Easy)")
    print("2. 🐳 Docker (Local/Server)")
    print("3. 📖 Show deployment guide")
    print("4. ❌ Exit")
    
    while True:
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            deploy_to_railway()
            break
        elif choice == "2":
            deploy_with_docker()
            break
        elif choice == "3":
            print("\n📖 Complete deployment guide available in DEPLOYMENT.md")
            print("🌐 Quick options:")
            print("   • Railway: https://railway.app (recommended)")
            print("   • Heroku: https://heroku.com")
            print("   • Vercel: https://vercel.com")
            print("   • Docker: Use provided Dockerfile")
            break
        elif choice == "4":
            print("👋 Goodbye!")
            sys.exit(0)
        else:
            print("❌ Invalid choice. Please enter 1-4.")

if __name__ == "__main__":
    main()