import numpy as np
import matplotlib.pyplot as plt
import torch
from torchvision import transforms, models
from PIL import Image
import umap
import argparse
import os
from pathlib import Path

# For demonstration purposes - this would be replaced with actual model imports
try:
    from segment_anything import sam_model_registry, SamPredictor
    SAM_AVAILABLE = True
except ImportError:
    SAM_AVAILABLE = False

try:
    import clip
    CLIP_AVAILABLE = True
except ImportError:
    CLIP_AVAILABLE = False

def extract_features(model_name, image_path, layer_name=None):
    """Extract features from a selected model for a given image."""
    image = Image.open(image_path).convert('RGB')
    
    if model_name == 'clip':
        if not CLIP_AVAILABLE:
            raise ImportError("CLIP not installed. Please install with 'pip install clip'")
        
        # Load CLIP model
        model, preprocess = clip.load('ViT-B/16')
        image_input = preprocess(image).unsqueeze(0)
        
        with torch.no_grad():
            features = model.encode_image(image_input)
        
        return features.cpu().numpy()
    
    elif model_name == 'sam':
        if not SAM_AVAILABLE:
            raise ImportError("SAM not installed. Please install segment_anything package")
        
        # Initialize SAM
        sam = sam_model_registry["vit_h"](checkpoint="path/to/sam_checkpoint.pth")
        predictor = SamPredictor(sam)
        
        # Convert PIL to numpy
        img_array = np.array(image)
        predictor.set_image(img_array)
        
        # Extract image embedding
        with torch.no_grad():
            features = predictor.features
        
        return features.cpu().numpy()
    
    elif model_name == 'mae':
        # Using ResNet as placeholder since MAE is not publicly available as easily
        model = models.resnet50(pretrained=True)
        
        # Remove classification head
        feature_extractor = torch.nn.Sequential(*list(model.children())[:-1])
        
        # Preprocess image
        preprocess = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])
        
        image_tensor = preprocess(image).unsqueeze(0)
        
        with torch.no_grad():
            features = feature_extractor(image_tensor)
        
        return features.squeeze().cpu().numpy()
    
    else:
        raise ValueError(f"Unknown model: {model_name}")

def visualize_features_umap(features_list, labels, title="UMAP Visualization of Features"):
    """Create a UMAP visualization of features."""
    # Stack all features
    all_features = np.vstack(features_list)
    
    # Apply UMAP for dimensionality reduction
    reducer = umap.UMAP(random_state=42)
    embedding = reducer.fit_transform(all_features)
    
    # Split embeddings back per model/dataset
    start_idx = 0
    embeddings = []
    for feat in features_list:
        end_idx = start_idx + feat.shape[0]
        embeddings.append(embedding[start_idx:end_idx])
        start_idx = end_idx
    
    # Plot
    plt.figure(figsize=(10, 8))
    colors = ['r', 'g', 'b', 'c', 'm', 'y', 'k']
    
    for i, (embed, label) in enumerate(zip(embeddings, labels)):
        plt.scatter(embed[:, 0], embed[:, 1], c=colors[i % len(colors)], 
                   label=label, alpha=0.7)
    
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.savefig('feature_umap_visualization.png', dpi=300)
    plt.show()

def main():
    parser = argparse.ArgumentParser(description="Visualize features from foundation models")
    parser.add_argument("--model", type=str, default="clip", choices=["clip", "sam", "mae"],
                       help="Foundation model to use for feature extraction")
    parser.add_argument("--images", type=str, nargs='+', required=True,
                       help="Paths to input images")
    
    args = parser.parse_args()
    
    features_list = []
    for img_path in args.images:
        features = extract_features(args.model, img_path)
        features_list.append(features)
    
    # Create labels from filenames
    labels = [Path(img).stem for img in args.images]
    
    visualize_features_umap(features_list, labels, 
                           title=f"UMAP Visualization of {args.model.upper()} Features")

if __name__ == "__main__":
    main() 