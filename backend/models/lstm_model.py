import os
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.nn.utils.rnn import pad_sequence
from torch.utils.data import DataLoader, TensorDataset

from utils.nlp import preprocess_for_basic_nlp
from .base_model import BaseModel

class LSTMClassifier(nn.Module):
    def __init__(self, vocab_size, embedding_dim=100, hidden_dim=128, output_dim=1):
        super(LSTMClassifier, self).__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        self.lstm = nn.LSTM(embedding_dim, hidden_dim, batch_first=True, bidirectional=True)
        self.fc = nn.Linear(hidden_dim * 2, output_dim)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        embedded = self.embedding(x)
        _, (hidden, _) = self.lstm(embedded)
        hidden = torch.cat((hidden[-2], hidden[-1]), dim=1)  # biLSTM: concat both directions
        out = self.fc(hidden)
        return self.sigmoid(out)

class LSTMModel(BaseModel):
    def __init__(self, name="LSTMModel"):
        super().__init__(name)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.token_to_idx = {"<pad>": 0, "<unk>": 1}
        self.model = None

    def build_vocab(self, texts):
        idx = 2
        for text in texts:
            tokens = preprocess_for_basic_nlp(text).split()
            for token in tokens:
                if token not in self.token_to_idx:
                    self.token_to_idx[token] = idx
                    idx += 1

    def preprocess(self, text):
        tokens = preprocess_for_basic_nlp(text).split()
        if len(tokens) == 0:
            return torch.tensor([[self.token_to_idx["<unk>"]]], dtype=torch.long).to(self.device)
        indices = [self.token_to_idx.get(tok, self.token_to_idx["<unk>"]) for tok in tokens]
        tensor = torch.tensor(indices, dtype=torch.long).unsqueeze(0).to(self.device)
        return tensor

    def predict(self, text):
        self.model.eval()
        tokens = preprocess_for_basic_nlp(text).split()
        if len(tokens) == 0:
            return 0.0
        with torch.no_grad():
            input_tensor = self.preprocess(text)
            output = self.model(input_tensor)
            return output.item()

    def predict_text(self, text):
        prob = self.predict(text)
        return "This is hate speech" if prob >= 0.5 else "This is not hate speech"

    def train_model(self, texts, labels, epochs=5, lr=0.001, max_len=200, batch_size=32):
        self.build_vocab(texts)
        vocab_size = len(self.token_to_idx)
        self.model = LSTMClassifier(vocab_size).to(self.device)

        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        criterion = nn.BCELoss()

        sequences = []
        valid_labels = []
        for text, label in zip(texts, labels):
            tokens = preprocess_for_basic_nlp(text).split()
            if len(tokens) == 0:
                continue
            indices = [self.token_to_idx.get(tok, self.token_to_idx["<unk>"]) for tok in tokens[:max_len]]
            sequences.append(torch.tensor(indices, dtype=torch.long))
            valid_labels.append(label)

        padded = pad_sequence(sequences, batch_first=True, padding_value=0)
        labels_tensor = torch.tensor(valid_labels, dtype=torch.float).unsqueeze(1)

        padded, labels_tensor = padded.to(self.device), labels_tensor.to(self.device)
        dataset = TensorDataset(padded, labels_tensor)
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

        for epoch in range(epochs):
            self.model.train()
            epoch_loss = 0.0
            for batch_x, batch_y in dataloader:
                optimizer.zero_grad()
                outputs = self.model(batch_x)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()
                epoch_loss += loss.item()
            print(f"Epoch {epoch+1}, Loss: {epoch_loss:.4f}")

    def save(self, model_path: str):
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'token_to_idx': self.token_to_idx
        }, model_path)

    def load(self, model_path: str):
        checkpoint = torch.load(model_path, map_location=self.device)
        self.token_to_idx = checkpoint['token_to_idx']
        vocab_size = len(self.token_to_idx)
        self.model = LSTMClassifier(vocab_size).to(self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
