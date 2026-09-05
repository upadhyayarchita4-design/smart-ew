import sys
import h5py


def inspect_h5(file_path):
    with h5py.File(file_path, "r") as f:

        print("\n" + "=" * 70)
        print("H5 DATASETS")
        print("=" * 70)

        def visitor(name, obj):
            # Skip the huge transmitter metadata section
            if name.startswith("metadata/transmitters"):
                return

            if isinstance(obj, h5py.Dataset):
                print(f"\nDATASET: {name}")
                print(f"  shape : {obj.shape}")
                print(f"  dtype : {obj.dtype}")

                if obj.size > 0:
                    try:
                        print(f"  sample: {obj[:5]}")
                    except Exception:
                        pass

            elif isinstance(obj, h5py.Group):
                print(f"GROUP:   {name}/")

        f.visititems(visitor)

        print("\n" + "=" * 70)
        print("ROOT ITEMS")
        print("=" * 70)

        for key in f.keys():
            print(key)

        print("=" * 70)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage:")
        print("python src/member1/inspect_h5_structure.py data/config_1.h5")
        sys.exit(1)

    inspect_h5(sys.argv[1])