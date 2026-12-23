//! `qrscan WIDTH HEIGHT < luma`: prints each QR code in one greyscale frame (a byte a pixel), one a line.
use std::io::Read;

fn main() {
    let size: Vec<usize> = std::env::args()
        .skip(1)
        .filter_map(|x| x.parse().ok())
        .collect();
    let mut luma = Vec::new();
    std::io::stdin()
        .read_to_end(&mut luma)
        .expect("reading the frame");
    let &[width, height] = &size[..] else {
        panic!("usage: qrscan WIDTH HEIGHT < luma")
    };
    assert!(
        width.checked_mul(height) == Some(luma.len()),
        "the frame isn't WIDTH x HEIGHT bytes"
    );
    let mut image =
        rqrr::PreparedImage::prepare_from_greyscale(width, height, |x, y| luma[y * width + x]);
    for grid in image.detect_grids() {
        if let Ok((_, text)) = grid.decode() {
            println!("{}", text.escape_default());
        }
    }
}
