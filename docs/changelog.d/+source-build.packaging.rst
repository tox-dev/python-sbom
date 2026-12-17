Building ``python-sbom-backend`` from source no longer needs Rust. This breaks the dependency cycle that prevented
packagers from building ``filelock`` on machines without Cargo.
