#!/usr/bin/env python3
"""
Test script for HuggingFaceGenerative model with local models
Place this file in: backend/test_local_models.py
Run from: backend/ directory
"""

import os
import sys
from pathlib import Path

# Add the current directory to Python path so we can import from models
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_model_loading():
    """Test that the models can be loaded from local files"""
    print("=" * 60)
    print("TESTING LOCAL MODEL LOADING")
    print("=" * 60)
    
    # Check if models_state directory exists
    models_dir = Path("models_state")
    if not models_dir.exists():
        print(f"❌ ERROR: {models_dir} directory not found!")
        print("Please run the download script first:")
        print("  cd models && python download_hf_generative.py")
        return False
    
    # Check subdirectories
    classifier_dir = models_dir / "classifier"
    generative_dir = models_dir / "generative"
    
    print(f"📁 Checking model directories:")
    print(f"  Classifier: {classifier_dir} {'✅' if classifier_dir.exists() else '❌'}")
    print(f"  Generative: {generative_dir} {'✅' if generative_dir.exists() else '❌'}")
    
    if not classifier_dir.exists() or not generative_dir.exists():
        print("❌ Model directories missing! Please run download script.")
        return False
    
    # Try to import the model
    try:
        from models.hf_generative import HuggingFaceGenerative
        print("✅ Successfully imported HuggingFaceGenerative")
    except ImportError as e:
        print(f"❌ Failed to import HuggingFaceGenerative: {e}")
        return False
    
    # Initialize the model with local files
    try:
        print("\n🔄 Initializing model with local files...")
        model = HuggingFaceGenerative(
            use_local_models=True,
            local_models_dir="./models_state"
        )
        print("✅ Model initialized successfully!")
        return model
    except Exception as e:
        print(f"❌ Failed to initialize model: {e}")
        return False

def test_model_predictions(model):
    """Test the model's prediction capabilities"""
    print("\n" + "=" * 60)
    print("TESTING MODEL PREDICTIONS")
    print("=" * 60)
    
    # Test cases
    test_texts = [
        "I love spending time with my friends",
        "This is a beautiful day",
        "I hate all people from that country",
        "You are stupid and worthless",
        "The weather is nice today"
    ]
    
    print("\n🧪 Testing classifier predictions:")
    print("-" * 40)
    
    for i, text in enumerate(test_texts, 1):
        try:
            # Test preprocessing
            preprocessed = model.preprocess(text)
            
            # Test prediction
            hate_score = model.predict(preprocessed)
            
            # Test text prediction (with explanation)
            explanation = model.predict_text(preprocessed)
            
            print(f"\n{i}. Text: \"{text}\"")
            print(f"   Hate Score: {hate_score:.4f}")
            print(f"   Classification: {'HATE' if hate_score > 0.5 else 'NOT HATE'}")
            print(f"   Explanation: {explanation[:100]}..." if len(explanation) > 100 else f"   Explanation: {explanation}")
            
        except Exception as e:
            print(f"❌ Error processing text {i}: {e}")
            continue
    
    print("\n✅ Prediction testing completed!")

def test_model_methods(model):
    """Test other model methods"""
    print("\n" + "=" * 60)
    print("TESTING MODEL METHODS")
    print("=" * 60)
    
    # Test model name
    print(f"📝 Model name: {model.name}")
    
    # Test if pipelines are loaded
    print(f"🔧 Classifier pipeline loaded: {'✅' if model.classifier_pipeline else '❌'}")
    print(f"🔧 Generative pipeline loaded: {'✅' if model.generative_pipeline else '❌'}")
    
    # Test model info
    print(f"🏷️  Classifier model: {model.classifier_model_name}")
    print(f"🏷️  Generative model: {model.generative_model_name}")
    print(f"📁 Using local models: {model.use_local_models}")
    print(f"📁 Local models directory: {model.local_models_dir}")

def run_interactive_test(model):
    """Run an interactive test where user can input text"""
    print("\n" + "=" * 60)
    print("INTERACTIVE TESTING")
    print("=" * 60)
    
    print("Enter text to test (or 'quit' to exit):")
    
    while True:
        user_input = input("\n📝 Your text: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
        
        if not user_input:
            print("Please enter some text!")
            continue
        
        try:
            # Get prediction
            hate_score = model.predict(user_input)
            explanation = model.predict_text(user_input)
            
            print(f"\n📊 Results:")
            print(f"   Hate Score: {hate_score:.4f}")
            print(f"   Classification: {'🚨 HATE SPEECH' if hate_score > 0.5 else '✅ NOT HATE SPEECH'}")
            print(f"\n💬 Detailed Analysis:")
            print(f"   {explanation}")
            
        except Exception as e:
            print(f"❌ Error: {e}")

def main():
    """Main test function"""
    print("🧪 HUGGINGFACE LOCAL MODEL TESTER")
    print("=" * 60)
    
    # Test model loading
    model = test_model_loading()
    if not model:
        return
    
    # Test model methods
    test_model_methods(model)
    
    # Test predictions
    test_model_predictions(model)
    
    # Ask if user wants interactive testing
    print("\n" + "=" * 60)
    response = input("🤔 Would you like to test with your own text? (y/n): ").lower().strip()
    
    if response in ['y', 'yes']:
        run_interactive_test(model)
    
    print("\n🎉 Testing completed!")

if __name__ == "__main__":
    main()