import json

def flip_labels(input_path='emails.json', output_path='emails_fixed.json'):
    # Load the data
    with open(input_path, 'r') as f:
        data = json.load(f)

    # Flip each label
    for item in data:
        if 'label' in item and isinstance(item['label'], (int, float)):
            item['label'] = abs(item['label'] - 1.0)

    # Save it back
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)

    print(f"Labels flipped and saved to '{output_path}'.")

if __name__ == "__main__":
    flip_labels()
